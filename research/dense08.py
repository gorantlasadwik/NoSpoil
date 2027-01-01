"""Paced dense speech stress test. Run from the repository root."""
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--cpu", type=int, help="Limit this probe to one logical CPU")
parser.add_argument("--threads", type=int, choices=(1, 2), default=2)
parser.add_argument("--experiment", choices=("standard", "earlier", "batch", "quiet", "phrases"), default="standard")
args = parser.parse_args()

sys.path.insert(0, "tools")
import numpy as np
import psutil
import tinyasr
from draft import pack
from multilingual import decode
import streaming
from streaming import BufferedDraft, DraftStream

lab = Path("research/lab")
proc = psutil.Process()
if args.cpu is not None:
    proc.cpu_affinity([args.cpu])
if args.experiment == "earlier":
    DraftStream.SOFT = 9 * 16000
elif args.experiment == "batch":
    # Benchmark-only prototype. Measure completion, not preview freshness.
    class Coalesced(DraftStream):
        def __init__(self, *params):
            super().__init__(*params)
            self.buf = b""

        def push(self, block):
            self.buf += block
            if len(self.buf) < 32000:
                return []
            out = super().push(self.buf[:32000])
            self.buf = self.buf[32000:]
            return out

        def finish(self):
            return (super().push(self.buf) if self.buf else []) + super().finish()

    streaming.DraftStream = Coalesced

if args.experiment == "quiet":
    class PauseDraft(DraftStream):
        def push(self, block):
            words = super().push(block)
            if self.quiet >= self.RATE * 2 // 5 and self.size > self.quiet:
                words.extend(self._end())
                self.rotations += 1
            return words
    streaming.DraftStream = PauseDraft

engine=tinyasr.Model(pack(lab,'en'),vad=pack(lab,'vad'),threads=args.threads,offline=True)
x=decode(lab/'rapid.wav')
active=np.flatnonzero(np.abs(x.astype('i4'))>128)
turn=bytes(12800)+x[active[0]:active[-1]+1].tobytes()+bytes(32000)
pcm=(turn*8).ljust(110*32000,b'\0')
assert len(pcm)==110*32000
observed=[];seen=[];revisions=[];lag=[];finals=[]
def receive(words,delay,n,age):
    if words:finals.append(delay)
    for w in words: observed.append((w.text,w.start,w.end,max(0,age+n/10-w.end)))
    seen.extend(w.start for w in words if w.text.lower().strip(".,!?")=="who")
def revise(words,delay,n,age):
    if words:revisions.append(delay)
status='complete'
with BufferedDraft(engine,'en',receive,revise,phrases=args.experiment=='phrases') as stream:
    start=time.monotonic()
    try:
        for j in range(1100):
            due=start+(j+1)/10
            time.sleep(max(0,due-time.monotonic()))
            lag.append(time.monotonic()-due)
            stream.submit(pcm[j*3200:(j+1)*3200],due)
        stream.finish()
    except (TimeoutError,BufferError) as e:
        status=str(e)
print(json.dumps(dict(input_sha256=hashlib.sha256(pcm).hexdigest(),cpu=proc.cpu_affinity(),threads=args.threads,
      status=status,packets=stream.submitted,processed=stream.processed,queue=stream.peak,
      intake_s=max(lag),max_decoder_age_s=stream.max_age,rtf=stream.busy/(stream.submitted/10),
      expected=32,hits=seen,experiment=args.experiment,forced=stream.decoder.forced,
      words=observed,peak_call=stream.peak_call,preview_count=len(revisions),max_commit_delay_s=max(finals,default=None),
      elapsed=time.monotonic()-start,automatic=False)),flush=True)
assert status=='complete' and len(seen)==32 and stream.submitted==stream.processed==1100
