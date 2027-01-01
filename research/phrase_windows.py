"""Compare phrase policies without access to reference text during inference."""
import json
import sys
import time
import tinyasr
from slr66 import clips, lab, errors, summary, pack
from multilingual import decode
from streaming import PhraseDraft


def compare(extended):
    pool = list(clips())
    if extended:
        from indic_validation07 import validation, evaluate
        prior = {f.stem for f, _ in pool}
        pool = list(evaluate(validation))
        assert all(f.stem not in prior for f, _ in pool)
    model = tinyasr.Model(pack(lab, 'te'), vad=pack(lab,'vad'), offline=True, threads=1)
    options = {'short': (150,8), 'selected': None}
    if not extended and '--all' in sys.argv:
        options.update(longer=(280,8), patient=(150,16), both=(280,16))
    results = {}
    for name, config in options.items():
        rows = []
        for path, ref in pool:
            data = decode(path).tobytes()
            t = time.monotonic()
            words = []
            with PhraseDraft(model,'te') as decoder:
                if config is not None:
                    decoder.limit, decoder.pause = config
                for i in range(0,len(data),3200):
                    words.extend(decoder.push(data[i:i+3200]))
                words.extend(decoder.finish())
                assert decoder.base*2 == len(data)
            elapsed = time.monotonic()-t
            text = ''.join((' ' if i and not w.join else '')+w.text for i,w in enumerate(words))
            rows.append(dict(id=path.stem, seconds=len(data)/32000, elapsed=elapsed,
                             forced=decoder.forced, **errors(ref,text)))
        results[name]=rows
    scores = {key:summary(items) for key,items in results.items()}
    print(json.dumps(dict(summary=scores,rows=results,paced=False,automatic=False),indent=2))


if __name__=='__main__':
    compare('--extended' in sys.argv)
