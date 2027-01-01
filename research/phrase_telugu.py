"""Compare both delayed draft paths on the same read speech without pacing."""
import json
import time
import tinyasr
from slr66 import clips, lab, errors, summary, pack
from multilingual import decode
from streaming import DraftStream, PhraseDraft


def compare():
    model = tinyasr.Model(pack(lab, 'te'), vad=pack(lab,'vad'), offline=True, threads=1)
    rows = {'incremental': [], 'phrases': []}
    for path, ref in clips():
        data = decode(path).tobytes()
        for key, cls in [('incremental', DraftStream), ('phrases', PhraseDraft)]:
            t = time.monotonic()
            words = []
            with cls(model,'te') as decoder:
                if cls is PhraseDraft:
                    decoder.limit, decoder.pause = 150, 8  # pre-adjustment control
                for i in range(0,len(data),3200):
                    words.extend(decoder.push(data[i:i+3200]))
                words.extend(decoder.finish())
                assert decoder.base*2 == len(data)
            elapsed = time.monotonic()-t
            text = ''.join((' ' if i and not w.join else '')+w.text for i,w in enumerate(words))
            rows[key].append(dict(id=path.stem, seconds=len(data)/32000, elapsed=elapsed,
                                  forced=decoder.forced, **errors(ref,text)))
    scores = {key:summary(items) for key,items in rows.items()}
    print(json.dumps(dict(summary=scores, rows=rows, paced=False, automatic=False), indent=2))


if __name__=='__main__':
    compare()
