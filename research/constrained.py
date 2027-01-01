"""120 min audio, one logical CPU, no host edits. Timings are offline replay measurements."""
from slr66 import lab,pack,time,json,Path
from multilingual import decode
import tinyasr as tr,psutil,gc
p=psutil.Process()
cpu=p.cpu_affinity()[-1]
p.cpu_affinity([cpu])
p.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
m=tr.Model(pack(lab,'en'),vad=pack(lab,'vad'),offline=True,threads=1)
clips={k:decode(lab/(k+'.wav')).tobytes() for k in ('new','quiet','rapid','noise','silence')}
assert all(len(b)==640000 for b in clips.values())
start=time.monotonic()
with Path('evidence/constrained-06.jsonl').open('w') as log:
 for minute in range(1,121):
    if minute==9:p.nice(psutil.NORMAL_PRIORITY_CLASS) # replay starvation mitigation from the original trial
    kind=list(clips)[(minute-1)%5]
    audio=bytes(160000)+clips[kind]+bytes(1120000)
    assert len(audio)==1920000
    words=[];peak=0
    def collect(events):
        for e in events:
            if isinstance(e,tr.Commit):words.extend(e.words)
    with m.stream(language='en') as stream:
        for i in range(0,len(audio),3200):
            now=time.monotonic()
            collect(stream.push(audio[i:i+3200]))
            peak=max(peak,time.monotonic()-now)
        flush=time.monotonic()
        collect(stream.finish())
        flush=time.monotonic()-flush
    gc.collect()
    names=[w.text.lower().strip(',.?!') for w in words]
    times=[round(w.start,3) for w,n in zip(words,names) if n=='who']
    expected=0 if kind=='silence' else 4 if kind=='rapid' else 1
    info=p.memory_info()
    row=dict(minute=minute,kind=kind,cpu=cpu,elapsed_s=time.monotonic()-start,rss=info.rss,peak=info.peak_wset,
       words=len(words),expected=expected,who=len(times),it=names.count('it'),missing=max(0,expected-len(times)),
       first_delta_s=round(times[0]-(6 if kind=='rapid' else 13),3) if times and expected else None,
       max_push_s=peak,flush_s=flush)
    print(json.dumps(row),file=log,flush=True)
    if minute%10==0:print(minute,round(row['elapsed_s'],1),flush=True)
