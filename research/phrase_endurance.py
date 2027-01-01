"""Two hours of fixed input, accelerated on one logical CPU. No pacing claims."""
from paced08 import sources, lab, pack, tinyasr, psutil, hashlib, monotonic, sys, json
from streaming import PhraseDraft

proc = psutil.Process()
proc.cpu_affinity([int(sys.argv[1])])
start = monotonic()
model = tinyasr.Model(pack(lab,"en"),vad=pack(lab,"vad"),offline=True,threads=1)
init = monotonic()-start
started = monotonic()
last = 0
with PhraseDraft(model, 'en') as stream:
    for minute in range(120):
        name, data, target, expected = sources[minute%len(sources)]
        raw = (bytes(64000)+data.tobytes()).ljust(1920000,bytes(1))
        assert len(raw)==1920000
        words = []
        for i in range(0,len(raw),3200):
            words.extend(stream.push(raw[i:i+3200]))
        if minute==119:
            words.extend(stream.finish())
        for w in words:
            assert w.start>=last and w.start<=w.end
            last = w.start
        hits = [w.start for w in words if w.text.lower().strip('.,!?')==target]
        print(json.dumps(dict(minute=minute+1, kind=name, sha256=hashlib.sha256(raw).hexdigest(),
              words=len(words), hits=hits, expected=expected, forced=stream.forced,
              rss=proc.memory_info().rss, elapsed=monotonic()-started)),flush=True)
        assert len(hits)==expected and (target or not words)
    assert stream.base==120*60*16000
    print(json.dumps(dict(cpu=proc.cpu_affinity(), paced=False, samples=stream.base,
              elapsed=monotonic()-started, init=init, automatic=False)),flush=True)
