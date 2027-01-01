"""Process 2 hours of synthetic material through bounded live sessions at CPU speed."""
from speech import lab,sys,psutil,time,verify,subprocess,ff,Path,json
import tinyasr as tr,gc
m=tr.Model(verify('en-ru-uk.tzf.gz','5215d4e6c90b9c119f1267862d83833ba5b6ea9c28c5df4ebefe4265e26f2f53'),vad=verify('vad.gz','4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13'),offline=True)
pcm=subprocess.check_output([ff.get_ffmpeg_exe(),'-loglevel','error','-i',str(lab/'new.wav'),'-ar','16000','-f','s16le','-'])
assert len(pcm)==640000
process=psutil.Process()
start=time.monotonic()
with Path('evidence/longrun.jsonl').open('w') as log:
    for minute in range(1,121):
        phrases=[];worst=0;final=0
        with m.stream(language='en') as stream:
            for i in range(600):
                t=time.monotonic()
                offset=(i%200)*3200
                events=stream.push(pcm[offset:offset+3200])
                worst=max(worst,time.monotonic()-t)
                for event in events:
                    if isinstance(event,tr.Commit):phrases.extend(w.text.lower().strip('.?!') for w in event.words)
            t=time.monotonic()
            for event in stream.finish():
                if isinstance(event,tr.Commit):phrases.extend(w.text.lower().strip('.?!') for w in event.words)
            final=time.monotonic()-t
        gc.collect()
        row=dict(audio_minute=minute,rss_bytes=process.memory_info().rss,peak_bytes=process.memory_info().peak_wset,elapsed_s=time.monotonic()-start,max_push_s=worst,flush_s=final,expected_openings=3,who=phrases.count('who'),it=phrases.count('it'),words=len(phrases))
        print(json.dumps(row),file=log,flush=True)
