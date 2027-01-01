"""P2 opt-in delayed live-caption experiment on authorised PCM fixtures only."""
import argparse,time,sys,pathlib,subprocess,json
from speech import lab,ff,verify
import tinyasr as tr
args=argparse.ArgumentParser()
args.add_argument('--delay-ms',type=int,required=True)
args.add_argument('--opt-in',action='store_true')
args.add_argument('--display',action='store_true')
options=args.parse_args()
if not options.opt_in or not 250<=options.delay_ms<=5000:sys.exit('Explicit opt-in and 250 to 5000 ms delay required.')
model=tr.Model(verify('en-ru-uk.tzf.gz','5215d4e6c90b9c119f1267862d83833ba5b6ea9c28c5df4ebefe4265e26f2f53'),vad=verify('vad.gz','4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13'),offline=True)
pcm=subprocess.check_output([ff.get_ffmpeg_exe(),'-loglevel','error','-i',str(lab/'new.wav'),'-ar','16000','-f','s16le','-'])
clock=time.perf_counter
start=clock()
queue=[]
def drain():
    while queue and queue[0][0]<=clock()-start:
        due,words=queue.pop(0)
        print(json.dumps(dict(state='delayed',latency_ms=round((clock()-start-words[0].start)*1000),word_count=len(words),late_ms=round((clock()-start-due)*1000))),flush=True)
        if options.display:print(' '.join(w.text for w in words),flush=True)
print(json.dumps(dict(state='buffering',requested_delay_ms=options.delay_ms,protection=False)),flush=True)
with model.stream(language='en') as session:
    for i in range(0,len(pcm)+1,3200):
        due=min(len(pcm),i+3200)/32000
        time.sleep(max(0,start+due-clock()));drain()
        events=session.push(pcm[i:i+3200]) if i<len(pcm) else session.finish()
        for ev in events:
            if isinstance(ev,tr.Commit) and ev.words:
                if len(queue)>=32:sys.exit('buffer_limit')
                queue.append((ev.words[-1].end+options.delay_ms/1000,ev.words))
        drain()
while queue:
    time.sleep(.05);drain()
print(json.dumps(dict(state='done',elapsed_s=clock()-start)))
