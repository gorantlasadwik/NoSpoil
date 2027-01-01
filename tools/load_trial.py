"""Run real concurrent speech work until the instrumented playback test exits."""
from pathlib import Path
from subprocess import Popen,PIPE,run
import os,sys,time,json,tempfile
from jobs import worker_flags
if len(sys.argv)>1:
    sys.path.insert(0,'research')
    from speech import lab,ff,verify,subprocess
    import tinyasr as tr
    pcm=subprocess.check_output([ff.get_ffmpeg_exe(),'-loglevel','error','-i',str(lab/'new.wav'),'-ar','16000','-f','s16le','-'])
    model=tr.Model(verify('en-ru-uk.tzf.gz','5215d4e6c90b9c119f1267862d83833ba5b6ea9c28c5df4ebefe4265e26f2f53'),vad=verify('vad.gz','4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13'),offline=True,threads=1)
    print('ready',flush=True)
    start=time.perf_counter()
    n=0
    while not Path(sys.argv[1]).exists() and time.perf_counter()-start<200:
        with model.stream(language='en') as stream:
            for i in range(0,len(pcm),3200):stream.push(pcm[i:i+3200])
            stream.finish()
        n+=1
    print(json.dumps(dict(sessions=n,audio_s=n*20,elapsed_s=time.perf_counter()-start)),flush=True)
else:
    with tempfile.TemporaryDirectory() as temp:
        stop=Path(temp)/'stop'
        child=Popen([sys.executable,__file__,stop],stdout=PIPE,text=True,creationflags=worker_flags('transcribe'))
        try:
            assert child.stdout.readline().strip()=='ready'
            p=run([sys.executable,'tools/playback.py'],timeout=180,capture_output=True,text=True,env={**os.environ,'NOSPOIL_TIMING_RUN':'loaded'})
        finally:
            stop.touch()
            child.wait(timeout=30)
        assert child.returncode==0
        report=json.loads(child.stdout.readline())
        report['player_exit']=p.returncode
        report['speech_threads']=1
        report['worker_flags']=worker_flags('transcribe')
        Path('evidence/load-trial.json').write_text(json.dumps(report,indent=2))
        print(report,p.stdout,p.stderr[-500:])
        raise SystemExit(p.returncode)
