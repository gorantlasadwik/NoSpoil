"""Fixed sparse 0.7.0 inputs, no text in the output. Separate intake and finalization."""
from acoustic06 import decode, lab, bed, whisper, mixed, np, tinyasr, pack
from streaming import BufferedDraft
from pathlib import Path
from time import monotonic,sleep
import sys, json, psutil, hashlib, platform

sources=[("rapid",decode(lab/'rapid.wav'),"who",4),("music",bed,"",0),
         ("whisper",whisper,"whispering",1),("silence",np.zeros(16,dtype="<i2"),"",0),
         ("speech_music",mixed,"who",1)]
def run(out,minutes=5):
    began=monotonic()
    model=tinyasr.Model(pack(lab,"en"),vad=pack(lab,"vad"),offline=True,threads=2)
    words=[];events=[];late=[];previews=[]
    def revise(ws,delay,n,age):
        previews.append(dict(block=n,delay=delay,count=len(ws),age=age))
    def receive(ws,delay,n,age):
        if ws:
            events.append(dict(block=n,delay=delay,count=len(ws),age=age))
            words.extend(ws)
    proc=psutil.Process()
    with out.open("x",encoding="utf8") as log,BufferedDraft(model,"en",receive,revise) as stream:
        def record(**row):
            print(json.dumps(row),file=log,flush=True)
        record(host=platform.platform(),threads=2,init=monotonic()-began,minutes=minutes)
        start=monotonic()
        for i in range(minutes):
            kind,x,trigger,target=sources[i%5]
            chunks=(bytes(64000)+x.tobytes()).ljust(1920000,b'\0')
            lateness=[]
            for j in range(600):
                due=start+(i*600+j+1)*.1
                sleep(max(0,due-monotonic()))
                now=monotonic()
                lateness.append(now-due)
                stream.submit(chunks[j*3200:(j+1)*3200],due)
            if i==minutes-1:stream.finish()
            late.extend(lateness)
            w=[t for t in words if 60*i<=t.start<60*(i+1)]
            hits=[t.start for t in w if trigger and t.text.lower().strip(".,!?")==trigger]
            record(minute=i+1,kind=kind,sha256=hashlib.sha256(chunks).hexdigest(),
                   expected=target,hits=hits,words=len(w),intake_ms=round(max(lateness)*1000,3),
                   rss=proc.memory_info().rss,blocks=stream.processed,queue=stream.peak,decoder=stream.max_age)
            print(i+1,len(hits),len(w),max(lateness),stream.max_age,flush=True)
            assert len(hits)==target and (target or not w)
        assert stream.processed==minutes*600
        assert all(a.start<=b.start for a,b in zip(words,words[1:]))
        record(events=events,previews=previews,max_intake_s=max(late),p99_intake_s=sorted(late)[int(len(late)*.99)],
               peak_queue=stream.peak,peak_decoder_s=stream.peak_call,max_wait_s=stream.max_lag,
               max_age_s=stream.max_age,rtf=stream.busy/(minutes*60),blocks=stream.processed,
               rotations=stream.decoder.rotations,automatic=False,elapsed=monotonic()-start)
if __name__=='__main__':run(Path(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 5)
