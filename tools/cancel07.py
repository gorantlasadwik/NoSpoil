"""PF06. Exercise real bundled Windows job workers and recover after interruption."""
import time,threading,tempfile,sys,zipfile,json
from pathlib import Path

def run():
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        app=root/'jobs'
        with zipfile.ZipFile('build/NoSpoil-jobs-0.8.0.zip') as z:z.extractall(app)
        sys.path.insert(0,str(app))
        from jobs import LocalEngine
        engine=LocalEngine(app/'nospoil.exe',draft_python=sys.executable)
        lab=Path('research/lab')
        source=lab/'rapid.wav'
        original=source.read_bytes()
        dest=root/'review.draft.srt'
        clock=time.perf_counter
        for operation,point in [('transcribe','queued'),('transcribe','transcribing'),('transcribe',.05),('transcribe',.70),('batch','progress')]:
            stop=threading.Event()
            events=[]
            marks={}
            def request():
                marks['stop']=clock()
                stop.set()
            def progress(event):
                state=event['state']
                events.append(state)
                if state==point and 'stop' not in marks:request()
                if state=='cancelling':marks['ack']=clock()
            timer=None
            if operation=='batch':
                folder=root/'files'
                folder.mkdir()
                original_srt=Path('fixtures/witness.srt').read_bytes()
                for i in range(100):(folder/f'{i}.srt').write_bytes(original_srt)
                args=[folder,'run'];kw={}
            else:
                args=[source,dest];kw=dict(packs=lab,language='en')
                if isinstance(point,float):
                    timer=threading.Timer(point,request)
                    timer.start()
            try:
                result=engine.run(operation,*args,progress=progress,cancel=stop,**kw)
                end=clock()
            finally:
                if timer:timer.cancel();timer.join()
            assert result.exit_code==3 and stop.is_set()
            delay=1000*(marks.get('ack',end)-marks['stop'])
            cleanup=1000*(end-marks['stop'])
            assert source.read_bytes()==original and not dest.exists() and not dest.with_suffix('.words.json').exists()
            partial=len(list(root.rglob('*.part')))
            print(json.dumps(dict(command=operation,requested_at=point,ack_ms=delay,worker_return_ms=cleanup,
                            incomplete=partial,states=events[:8],under_target=delay<=250 and cleanup<=5000)),flush=True)
            assert not partial
        assert engine.run('batch',folder,'resume').exit_code==0
        assert len(list(folder.glob('*.nospoil.srt')))==100 and all(p.read_bytes()==original_srt for p in folder.glob('*.srt'))
        assert engine.run('transcribe',source,dest,packs=lab,language='en').exit_code==0
        assert engine.run('inspect',dest).exit_code==0 and source.read_bytes()==original
        print(json.dumps(dict(batch_resumed=100,retry_draft_parsed=True,source_preserved=True)))
if __name__=='__main__':run()
