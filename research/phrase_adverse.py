"""Unpaced isolated phrase stress. Public metrics omit speech and recognized text."""
from acoustic06 import lab, decode, bed, whisper, mixed, np, tinyasr, pack, clean
from streaming import PhraseDraft
import json
import hashlib
import time


def run():
    model = tinyasr.Model(pack(lab,'en'), vad=pack(lab,'vad'), offline=True, threads=1)
    reference = 'who was the witness it was my sister'.split()
    rows = []
    for label, samples, count in [
        ('silence', np.zeros(320000, dtype='<i2'), 0),
        ('instrumental', bed, 0), ('whisper', whisper, None),
        ('speech_music', mixed, 1), ('quiet', decode(lab/'quiet.wav'), 1),
        ('noise', decode(lab/'noise.wav'), 1), ('clean', clean, 1),
        ('rapid', decode(lab/'rapid.wav'), 4),
    ]:
        raw = samples.tobytes()
        t = time.monotonic()
        words = []
        with PhraseDraft(model, 'en') as stream:
            for offset in range(0,len(raw),3200):
                words.extend(stream.push(raw[offset:offset+3200]))
            words.extend(stream.finish())
            assert stream.base == len(raw)//2
        words = [w.text.casefold().strip('.,!?') for w in words]
        rows.append(dict(case=label, sha256=hashlib.sha256(raw).hexdigest(),
                         elapsed=time.monotonic()-t, duration=len(raw)/32000, words=len(words),
                         expected=count, targets=words.count('whispering' if count is None else 'who'),
                         exact=words==reference*count if count is not None else None,
                         forced=stream.forced, automatic=False))
    print(json.dumps(rows, indent=2))
    assert all(r['exact'] for r in rows if r['case'] in ('clean','rapid','silence','instrumental'))


if __name__ == '__main__':
    run()
