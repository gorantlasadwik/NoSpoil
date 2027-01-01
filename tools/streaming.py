"""Draft-only streaming, 16 kHz mono signed little-endian PCM.
Keep a single recognizer. Finalize at a quiet boundary before the engine's
five-minute preview limit. Times always refer to the original input clock.
"""
from dataclasses import dataclass
from array import array
import sys

@dataclass(frozen=True)
class DraftWord:
    text: str
    start: float
    end: float
    join: bool

class DraftStream:
    RATE = 16000
    SOFT = 225 * RATE
    HARD = 285 * RATE

    def __init__(self, model, language):
        self.model, self.language = model, language
        self.base = self.size = self.quiet = 0
        self.rotations = self.forced = 0
        self.current = None
        self.preview = ()
        self.closed = False

    def _words(self, events):
        from tinyasr import Commit
        origin = self.base / self.RATE
        def converted(ws):
            return tuple(DraftWord(w.text,origin+w.start,origin+w.end,w.join) for w in ws)
        final=[]
        for event in events:
            if isinstance(event,Commit):
                final.extend(converted(event.words))
                self.preview=()
            elif hasattr(event,'open') and hasattr(event,'tail'):
                self.preview=converted((*event.open,*event.tail))
        return final

    def _end(self):
        stream, self.current = self.current, None
        if stream is None:
            return []
        try:
            return self._words(stream.finish())
        finally:
            self.preview=()
            stream.close()
            self.base += self.size
            self.size = self.quiet = 0

    def push(self, block):
        if self.closed:
            raise RuntimeError('stream_closed')
        if not isinstance(block, bytes) or not 0 < len(block) <= 32000 or len(block)%2:
            raise ValueError('expected_16khz_pcm')
        samples = array('h', block)
        if sys.byteorder != 'little':
            samples.byteswap()
        result = []
        if self.size >= self.SOFT and (self.quiet >= self.RATE or self.size+len(samples)>self.HARD):
            self.forced += int(self.quiet < self.RATE)
            result = self._end()
            self.rotations += 1
        if self.current is None:
            self.current = self.model.stream(language=self.language)
        self.quiet = self.quiet + len(samples) if max(samples)<=64 and min(samples)>=-64 else 0
        self.size += len(samples)
        try:
            result.extend(self._words(self.current.push(block)))
        except Exception:
            self.close()
            raise
        return result

    def finish(self):
        self.closed = True
        return self._end()

    def close(self):
        self.closed = True
        if self.current is not None:
            self.current.close()
            self.current = None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

class PhraseDraft:
    """Single-pass alternative for a slow decoder. Never revises a phrase.

    Use a longer Telugu window. Prefer a sustained pause, otherwise
    split at a low-energy boundary near the end. Every sample is consumed
    exactly once. A forced cut can split a word and needs review.
    """
    RATE = 16000
    FRAME = 320
    @staticmethod
    def policy(language):
        return (280, 8) if language == "te" else (150, 8)

    preview = ()

    def __init__(self, model, language):
        import numpy as np
        self.np = np
        self.limit, self.pause = self.policy(language)
        self.model, self.language = model, language
        self.base = self.size = self.quiet = self.forced = self.rotations = 0
        self.closed = False
        self.pending = bytearray()
        self.levels = []

    def _take(self, samples):
        np = self.np
        pcm = np.frombuffer(self.pending, dtype='<i2', count=samples).astype('f4')
        origin = self.base / self.RATE
        del self.pending[:samples*2]
        del self.levels[:samples//self.FRAME]
        self.base += samples
        self.size -= samples
        self.quiet = min(self.quiet, len(self.levels))
        if not pcm.any():
            return []
        pcm /= 32768
        chunks = (pcm[i:i+self.RATE].tobytes() for i in range(0, samples, self.RATE))
        decoded = self.model._native.transcribe(chunks, *self.model._languages(self.language))
        return [DraftWord(text, origin+start, origin+end, join)
                for _, words in decoded for text, start, end, join in words]

    def push(self, block):
        if self.closed:
            raise RuntimeError('stream_closed')
        if type(block) is not bytes or not 0 < len(block) <= 32000 or len(block)%2:
            raise ValueError('expected_16khz_pcm')
        self.pending.extend(block)
        self.size += len(block)//2
        out = []
        try:
            while self.size >= (len(self.levels)+1)*self.FRAME:
                frame = self.np.frombuffer(self.pending, dtype='<i2', count=self.FRAME,
                                           offset=len(self.levels)*self.FRAME*2)
                peak = max(int(frame.max()), -int(frame.min()))
                del frame
                self.levels.append(peak)
                self.quiet = self.quiet+1 if peak <= 64 else 0
                n = len(self.levels)
                if self.quiet >= self.pause and n >= 25:
                    cut = n
                elif n >= self.limit:
                    # Minimize peak energy in a 120 ms window, prefer later ties.
                    cut = min(range(n-3,n-41,-1), key=lambda k:max(self.levels[k-3:k+3]))
                    self.forced += 1
                else:
                    continue
                out.extend(self._take(cut*self.FRAME))
                self.rotations += 1
            return out
        except Exception:
            self.close()
            raise

    def finish(self):
        try:
            return self._take(self.size) if self.size else []
        finally:
            self.close()

    def close(self):
        self.closed = True
        self.pending.clear()
        self.levels.clear()
        self.size = self.quiet = 0

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


class BufferedDraft:
    """One capture thread, one decoder thread. Never discard audio to catch up.

    Submit contiguous 100 ms packets. Decoder backlog is capped at 2 seconds.
    An overflow or decode failure cancels the session and must be reported.
    """
    def __init__(self, model, language, receive, revise=None, *, phrases=False):
        from threading import Thread, Event
        from queue import Queue
        self.decoder = (PhraseDraft if phrases else DraftStream)(model, language)
        self.queue = Queue(maxsize=20)
        self.stop = Event()
        self.error = None
        self.receive = receive
        self.revise = revise
        self.peak = self.submitted = self.processed = 0
        self.max_lag = self.max_age = self.busy = self.peak_call = 0.
        self.closed = False
        self.worker = Thread(target=self._consume, name="caption-decode", daemon=True)
        self.worker.start()

    def _consume(self):
        from queue import Empty
        from time import monotonic
        try:
            last_preview=()
            with self.decoder as decoder:
                while not self.stop.is_set():
                    try:
                        item = self.queue.get(timeout=.1)
                    except Empty:
                        if not self.closed:
                            continue
                        item = None
                    if self.stop.is_set():
                        break
                    t = monotonic()
                    if item is None:
                        words = decoder.finish()
                    else:
                        packet, stamp = item
                        self.max_lag = max(self.max_lag, t-stamp)
                        # Native streaming previews cost more on small blocks.
                        # Batch only packets that have already arrived.
                        while len(packet) < 32000:
                            try:
                                block, stamp = self.queue.get_nowait()
                            except Empty:
                                break
                            packet += block
                        words = decoder.push(packet)
                        self.processed += len(packet)//3200
                    cost = monotonic()-t
                    self.busy += cost
                    self.peak_call = max(self.peak_call,cost)
                    if self.stop.is_set():
                        break
                    if self.processed:
                        age = max(0.,monotonic()-stamp)
                        self.max_age = max(self.max_age,age)
                        if age > 2.0:
                            raise TimeoutError("decoder_overrun")
                        delay = max(0.,age+self.processed/10-words[-1].end) if words else None
                        self.receive(words, delay, self.processed, age)
                        if self.revise and (last_preview!=decoder.preview or words and decoder.preview):
                            last_preview=decoder.preview
                            lag=max(0.,age+self.processed/10-last_preview[-1].end) if last_preview else None
                            self.revise(last_preview,lag,self.processed,age)
                    if item is None:
                        break
        except BaseException as exc:
            self.error = exc
            self.stop.set()

    def submit(self, packet, stamp):
        from queue import Full
        if self.error:
            raise self.error
        if self.closed or self.stop.is_set():
            raise RuntimeError('stream_closed')
        from math import isfinite
        if not isfinite(stamp):raise ValueError('invalid_capture_time')
        if type(packet) is not bytes or len(packet)!=3200:
            raise ValueError('expected_100ms_packet')
        try:
            self.queue.put_nowait((packet,stamp))
        except Full:
            self.stop.set()
            raise BufferError('capture_overrun') from None
        self.submitted += 1
        self.peak = max(self.peak,self.queue.qsize())

    def finish(self):
        self.closed = True
        self.worker.join(5)
        if self.worker.is_alive():
            self.stop.set()
            raise TimeoutError('decoder_timeout')
        if self.error:
            raise self.error
        if self.processed!=self.submitted or self.stop.is_set():
            raise BufferError('incomplete_input')

    def close(self):
        self.stop.set()
        self.worker.join(5)
        if self.worker.is_alive():
            raise TimeoutError('decoder_timeout')

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def live():
    """Opt-in delayed captions for an authorized, real-time PCM pipe."""
    import argparse, json, time
    from pathlib import Path
    from importlib.metadata import version
    from draft import pack, LANGUAGES
    import tinyasr
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--packs',required=True,type=Path)
    parser.add_argument('--language',required=True,choices=sorted(set(LANGUAGES)-{'mixed'}))
    parser.add_argument('--delayed-preview',required=True,action='store_true')
    parser.add_argument('--phrases',action='store_true',
                        help='Decode once per phrase on slower CPUs. Buffers up to 3 s (Telugu 5.6 s) before decoding.')
    args=parser.parse_args()
    if version('tinyasr')!='0.3.0':
        raise ValueError('runtime_revision')
    model=tinyasr.Model(pack(args.packs,args.language),vad=pack(args.packs,'vad'),offline=True,threads=1 if args.phrases else 2)
    def revise(words,delay,blocks,age):
        print(json.dumps(dict(draft=True,action='replace_preview',through_ms=blocks*100,
                              delay_ms=None if delay is None else round(delay*1000),
                              text=''.join((' ' if i and not w.join else '')+w.text
                                           for i,w in enumerate(words))),ensure_ascii=False),flush=True)
    def show(words,delay,blocks,age):
        stats = {}
        if args.phrases:
            stats = dict(buffered_ms=round(stream.decoder.size/16), forced_cuts=stream.decoder.forced)
            if words:
                stats['first_word_delay_ms'] = round(max(0.,age+blocks/10-words[0].end)*1000)
        if words:
            print(json.dumps(dict(draft=True,action="commit_and_clear_preview",**stats,delay_ms=round(delay*1000),through_ms=blocks*100,
                                  text=''.join((' ' if i and not w.join else '')+w.text
                                               for i,w in enumerate(words))),ensure_ascii=False),flush=True)
        elif blocks//10!=show.last:
            print(json.dumps(dict(draft=True,through_ms=blocks*100,processing_ms=round(age*1000),**stats)),flush=True)
        show.last=blocks//10
    show.last=-1
    sys.stdout.reconfigure(encoding="utf-8")
    print("Delayed draft · 16 kHz mono s16le · no automatic edits",file=sys.stderr,flush=True)
    if args.phrases:
        seconds = PhraseDraft.policy(args.language)[0]/50
        print(f"Single-pass phrases · up to {seconds:g} s buffering plus decode time · review forced cuts",file=sys.stderr,flush=True)
    with BufferedDraft(model,args.language,show,revise,phrases=args.phrases) as stream:
        while packet:=sys.stdin.buffer.read(3200):
            if len(packet)%2:raise ValueError("incomplete_sample")
            stream.submit(packet.ljust(3200,b'\0'),time.monotonic())
        stream.finish()


if __name__=="__main__":
    try:
        live()
    except (BufferError,TimeoutError,ValueError,RuntimeError,OSError) as exc:
        print("Draft stopped. Check the input, model or decoder load.",type(exc).__name__,file=sys.stderr)
        sys.exit(1)
