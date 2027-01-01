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
        self.closed = False

    def _words(self, events):
        from tinyasr import Commit
        origin = self.base / self.RATE
        return [DraftWord(w.text, origin+w.start, origin+w.end, w.join)
                for event in events if isinstance(event, Commit) for w in event.words]

    def _end(self):
        stream, self.current = self.current, None
        if stream is None:
            return []
        try:
            return self._words(stream.finish())
        finally:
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
