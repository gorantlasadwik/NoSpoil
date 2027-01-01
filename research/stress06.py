"""T08. Two audio hours of sparse playback on one logical processor, accelerated."""
from acoustic06 import *
import gc,psutil
p=psutil.Process()
p.cpu_affinity([p.cpu_affinity()[0]])
engine=tinyasr.Model(pack(lab,'en'),vad=pack(lab,'vad'),offline=True,threads=1)
sources=[('whisper',whisper,1,'whispering',None),('music',bed,0,'',None),('silence',np.zeros(16,dtype='<i2'),0,'',None),('rapid',decode(lab/'rapid.wav'),4,'who',1.0)]
start=time.perf_counter()
with Path('evidence/whisper-stress-06.jsonl').open('w') as log:
    for minute in range(1,121):
        # A complete four-condition block every 12 minutes. Remaining minutes are digital silence.
        kind,audio,expected,trigger,onset=sources[(minute-1)%12 if (minute-1)%12<4 else 2]
        signal=np.zeros(60*16000,dtype='<i2')
        signal[32000:32000+len(audio)]=audio
        pcm=signal.tobytes()
        committed=[];peak=0
        def coll(events):
            for event in events:
                if isinstance(event,tinyasr.Commit):committed.extend(event.words)
        with engine.stream(language='en') as stream:
            for i in range(0,len(pcm),3200):
                t=time.perf_counter();coll(stream.push(pcm[i:i+3200]))
                peak=max(peak,time.perf_counter()-t)
            coll(stream.finish())
        hits=[w.start for w in committed if w.text.lower().strip('.,!?')==trigger]
        gc.collect()
        record=dict(audio_min=minute,kind=kind,expected=expected,hits=len(hits),words=len(committed),
            delta=hits[0]-2-onset if onset!=None and hits else None,peak_push=peak,wall=time.perf_counter()-start,
            rss=p.memory_info().rss,peak=p.memory_info().peak_wset)
        print(json.dumps(record),file=log,flush=True)
        if minute%20==0:print(minute,round(record['wall'],2),flush=True)
