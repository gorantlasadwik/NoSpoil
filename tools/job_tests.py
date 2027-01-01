"""PF06 local worker cancellation on generated inputs, plus SDK/CLI parity."""
from jobs import LocalEngine
from pathlib import Path
import json,sys,threading,time,hashlib,tempfile
exe=Path('target/release/nospoil.exe')
engine=LocalEngine(exe,draft_python=sys.executable)
def verify(phase,*args,trigger=None,**options):
    stop=threading.Event()
    trace=[]
    stamps=[]
    def progress(record):
        trace.append(record)
        if trigger==record['state'] and not stamps:
            stamps.append(time.perf_counter());stop.set()
        if record['state']=='cancelling':stamps.append(time.perf_counter())
    result=engine.run(phase,*args,cancel=stop,progress=progress,**options)
    assert 'sister' not in json.dumps(trace)
    if trigger:
        finish=time.perf_counter()
        assert result.exit_code==3,result
        ack=(stamps[1]-stamps[0])*1000 if len(stamps)>1 else None
        print(json.dumps(dict(operation=phase,trigger=trigger,ack_ms=ack,worker_return_ms=(finish-stamps[0])*1000)))
    else:
        assert result.exit_code==0,result
        print(json.dumps(dict(operation=phase,records=len(trace),ok=True)))
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    s=Path('fixtures/witness.srt')
    orig=s.read_bytes()
    p=root/'approved.json'
    verify('inspect',s)
    verify('analyse',s)
    verify('project',s,p,'fixture-v1','en','1:4:15100000')
    verify('evidence',s,'fixtures/witness.words.json','fixture-v1')
    verify('validate',s,p)
    verify('export',s,p,root/'witness.srt')
    assert (root/'witness.srt').read_bytes()==Path('fixtures/expected.srt').read_bytes()
    verify('export',s,p,root/'never.srt',trigger='queued')
    assert not (root/'never.srt').exists()
    verify('transcribe',Path('research/lab/new.wav'),root/'tiny.draft.srt',language='en',packs=Path('research/lab'))
    verify('inspect',root/'tiny.draft.srt')
    assert s.read_bytes()==orig
    work=root/'batch';work.mkdir()
    for i in range(100): (work/f'{i}.srt').write_bytes(orig)
    verify('batch',work,'run',trigger='progress')
    partial=list(work.glob('*.part'))
    print(json.dumps(dict(incomplete_temps=len(partial))))
    assert all(f.read_bytes()==orig for f in work.glob('*.srt'))
    verify('batch',work,'resume')
    assert len(list(work.glob('*.nospoil.srt')))==100
    assert not partial,'orphaned temporary output'
