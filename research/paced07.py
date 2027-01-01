"""T08. Continuous paced replay, bounded native recordings. No recording, caption or project writes.
Run at repository root with the test lab prepared as for stress06.py.
"""
from acoustic06 import bed, whisper, lab, pack, decode, np, tinyasr
import sys, os, time, json, hashlib, psutil, platform, importlib.metadata
from pathlib import Path
from streaming import DraftStream

def run(minutes, out):
    proc = psutil.Process()
    cpu = proc.cpu_affinity()[-1]
    proc.cpu_affinity([cpu])
    patterns = [
        ('rapid', decode(lab / 'rapid.wav'), 'who', 4, 1.0),
        ('music', bed, '', 0, None),
        ('whisper', whisper, 'whispering', 1, None),
        ('silence', np.zeros(16,dtype='<i2'), '', 0, None),
        ('speech_music', np.clip(bed.astype('int32') + decode(lab/'new.wav'),-32768,32767).astype('<i2'), 'who', 1, 8.0),
    ]
    sources = []
    for name, audio, word, count, offset in patterns:
        signal = np.zeros(60*16000,dtype='<i2')
        signal[32000:32000+len(audio)] = audio
        sources.append((name,signal.tobytes(),word,count,offset))
    clock = time.monotonic
    init = clock()
    engine = tinyasr.Model(pack(lab,'en'),vad=pack(lab,'vad'),offline=True,threads=1)
    with out.open('x',encoding='utf8') as log, DraftStream(engine,'en') as stream:
        def write(**data):
            print(json.dumps(data,allow_nan=False),file=log,flush=True)
        write(platform=platform.platform(),cpu=cpu,logical=psutil.cpu_count(),threads=1,
              runtime=importlib.metadata.version("tinyasr"),minutes=minutes,init_s=clock()-init,
              inputs={s[0]:hashlib.sha256(s[1]).hexdigest() for s in sources})
        start = clock()
        last = 0
        for m in range(minutes):
            name,pcm,trigger,expected,onset=sources[m%len(sources)]
            committed=[]
            peak=late=busy=back=0
            def collect(events):
                for e in events:
                    if isinstance(e,tinyasr.Commit):
                        committed.extend(e.words)
            for j in range(600):
                due=start+m*60+(j+1)*0.1
                time.sleep(max(0,due-clock()))
                t=clock()
                late=max(late,t-due)
                collect(stream.push(pcm[j*3200:(j+1)*3200]))
                elapsed=clock()-t
                busy+=elapsed
                peak=max(peak,elapsed)
            flush=0
            if m==minutes-1:
                t=clock()
                collect(stream.finish())
                flush=clock()-t
            hits=[]
            for w in committed:
                if w.start < last:back+=1
                last=w.start
                if w.text.casefold().strip('.,!?')==trigger and trigger:hits.append(round(w.start-m*60,3))
            info=proc.memory_info()
            write(rotations=stream.rotations,forced=stream.forced,minute=m+1,kind=name,expected=expected,hits=hits,words=len(committed),
                  missed=max(0,expected-len(hits)),backwards=back,
                  drift_ms=round(1000*(hits[0]-2-onset)) if hits and onset!=None else None,
                  rss=info.rss,peak=getattr(info,'peak_wset',info.rss),wall_s=round(clock()-start,3),
                  rtf=(busy+flush)/60,slowest_s=peak,late_s=late,flush_s=flush)
            if (m+1)%10==0:print(m+1,'minutes',flush=True)

if __name__=='__main__':
    run(120,Path(sys.argv[1]))
