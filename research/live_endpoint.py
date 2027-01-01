"""Opt-in paced PCM test. Finalise a stream on sustained silence and report every error."""
from speech import lab,ff,verify,np,subprocess,time,json,Path
import argparse,tinyasr as tr
parser=argparse.ArgumentParser()
parser.add_argument('--opt-in',action='store_true',required=True)
parser.add_argument('--adaptive',action='store_true')
parser.add_argument('--display',action='store_true')
parser.add_argument('--delay-ms',type=int,required=True)
parser.add_argument('--case',choices=['new','quiet','silence','noise'],default='new')
args=parser.parse_args()
if not 250<=args.delay_ms<=5000:parser.error('Delay outside 250 to 5000 ms')
model=tr.Model(verify('en-ru-uk.tzf.gz','5215d4e6c90b9c119f1267862d83833ba5b6ea9c28c5df4ebefe4265e26f2f53'),vad=verify('vad.gz','4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13'),offline=True,threads=1)
pcm=subprocess.check_output([ff.get_ffmpeg_exe(),'-loglevel','error','-i',str(lab/(args.case+'.wav')),'-ar','16000','-f','s16le','-'])
start=time.monotonic()
delay=args.delay_ms/1000
queue=[];observed=[];latencies=[];busy=0;max_queue=0
def now():return time.monotonic()-start
def emit(**record):print(json.dumps(record),flush=True)
def drain():
    while queue and queue[0][0]<=now():
        due,base,words=queue.pop(0)
        latency=round((now()-base-words[0].start)*1000)
        latencies.append(latency)
        observed.extend(w.text.lower().strip('.?!') for w in words)
        emit(state='delayed',latency_ms=latency,late_ms=round((now()-due)*1000),word_count=len(words),first_word_ms=round((base+words[0].start)*1000))
        if args.display:print(' '.join(w.text for w in words),flush=True)
def commit(events,base):
    global max_queue
    for event in events:
        if not isinstance(event,tr.Commit) or not event.words:continue
        if len(queue)>=32:raise RuntimeError('buffer_limit')
        queue.append((base+event.words[-1].end+delay,base,event.words))
        max_queue=max(max_queue,len(queue))
emit(state='buffering',adaptive=args.adaptive,case=args.case,requested_delay_ms=args.delay_ms,protection=False)
from collections import deque
levels=deque(maxlen=100)
pos=0
while pos<len(pcm):
    base=pos/32000
    speaking=False;quiet=0
    with model.stream(language='en') as session:
        while pos<len(pcm):
            block=pcm[pos:pos+1600]
            pos+=len(block)
            time.sleep(max(0,pos/32000-now()));drain()
            t=now()
            volume=float(np.frombuffer(block,'<i2').std())
            levels.append(volume)
            floor=sorted(levels)[len(levels)//5] if args.adaptive and len(levels)>=10 else 0
            if volume>max(30,1.35*floor):
                speaking=True;quiet=0
            else:quiet+=1
            commit(session.push(block),base)
            busy+=now()-t
            if speaking and quiet>=9 or pos/32000-base>=15:break
        t=now();commit(session.finish(),base);busy+=now()-t
        drain()
while queue:
    time.sleep(max(0,queue[0][0]-now()));drain()
expected=[] if args.case=='silence' else 'who was the witness it was my sister'.split()
emit(state='done',elapsed_s=round(now(),3),peak_queue=max_queue,rtf_without_pacing=round(busy/(len(pcm)/32000),4),words=len(observed),exact=observed==expected,max_latency_ms=max(latencies,default=None),protection=False)
