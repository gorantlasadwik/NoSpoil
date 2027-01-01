"""Local Python SDK for trusted callers with an explicit NoSpoil executable.
The caller owns paths and a private writable directory. No site messaging.
"""
from pathlib import Path
import json,os,queue,subprocess,sys,threading,time
from dataclasses import dataclass

@dataclass(frozen=True)
class JobResult:
    exit_code:int
    completed:int
    error:str|None=None
    action:str|None=None

def worker_flags(operation):
    flags=getattr(subprocess,'CREATE_NO_WINDOW',0)
    if operation in ('transcribe','batch'):
        flags|=getattr(subprocess,'BELOW_NORMAL_PRIORITY_CLASS',0)
    return flags

class LocalEngine:
    def __init__(self,executable,*,draft_python=None):
        self.exe=Path(executable).resolve(strict=True)
        self.python=Path(draft_python).resolve(strict=True) if draft_python else None

    def capabilities(self):
        return dict(version=1,formats=['srt','vtt'],inspect_only=['ass','ssa'],
                    network=False,automatic=False,draft_worker=self.python is not None,
                    commands=['inspect','project','detect','analyse','evidence','validate','audit','export','original','batch','transcribe'])

    def run(self,operation,*args,cancel=None,progress=None,language=None,packs=None,english_packs=None,indic_packs=None):
        """Emit only CLI records and coarse state changes. Call on a worker thread."""
        if operation not in self.capabilities()['commands']:
            return JobResult(1,0,'unsupported_feature','Inspect capabilities')
        cancel=cancel or threading.Event()
        notify=progress or (lambda record:None)
        def state(label):notify(dict(version=1,state=label))
        state('queued')
        if cancel.is_set():return JobResult(3,0,'cancelled','Resume from verified files')
        argv=[self.exe,operation,*args]
        if operation=='transcribe' and self.python:
            from draft import LANGUAGES
            if not packs or language not in LANGUAGES or len(args)!=2:
                return JobResult(1,0,'bad_input','Choose local weights, language and a new draft')
            argv=[self.python,Path(__file__).with_name('draft.py').resolve(),*args,'--packs',packs,'--lang',language]
            if indic_packs:argv.extend(['--indic-packs',indic_packs])
            if language=='mixed' and english_packs:argv.extend(['--english-packs',english_packs])
        step={'transcribe':'transcribing','analyse':'analysing','evidence':'analysing',
              'validate':'validating','export':'exporting','original':'exporting','batch':'batch'}
        state(step.get(operation,'inspecting'))
        if cancel.is_set():return JobResult(3,0,'cancelled','Check completed files')
        try:
            proc=subprocess.Popen(list(map(str,argv)),stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                                  stdin=subprocess.DEVNULL,shell=False,creationflags=worker_flags(operation))
        except OSError:
            return JobResult(1,0,'worker_unavailable','Check the local installation')
        events=queue.Queue(64)
        finished=threading.Event()
        def pump(pipe,is_error):
            with pipe:
                for line in pipe:
                    while not finished.is_set():
                        try:events.put((line,is_error),timeout=.02);break
                        except queue.Full:continue
        readers=[threading.Thread(target=pump,args=(pipe,i==1),daemon=True) for i,pipe in enumerate([proc.stdout,proc.stderr])]
        for reader in readers:reader.start()
        count=0
        failure={}
        try:
            while proc.poll() is None or any(t.is_alive() for t in readers) or not events.empty():
                if cancel.is_set() and proc.poll() is None:
                    state('cancelling')
                    proc.terminate()
                    try:proc.wait(timeout=2)
                    except subprocess.TimeoutExpired:proc.kill();proc.wait()
                    state('cancelled')
                    return JobResult(3,count,'cancelled','Inspect partial files and resume verified work')
                try:line,err=events.get(timeout=.02)
                except queue.Empty:continue
                try:record=json.loads(line)
                except (UnicodeDecodeError,ValueError):continue
                if not isinstance(record,dict):continue
                if err:
                    if 'error' in record:failure=record
                    continue
                if 'item' in record or 'cue' in record:count+=1
                notify(dict(version=1,state='progress',result=record))
            code=proc.wait()
            state({0:'complete',2:'partial',3:'cancelled'}.get(code,'failed'))
            return JobResult(code,count,failure.get('error') or ('worker_failure' if code not in (0,2) else None),failure.get('action'))
        finally:
            finished.set()
            if proc.poll() is None:proc.kill();proc.wait()
            for reader in readers:reader.join(timeout=1)

if __name__=='__main__':
    # No draft worker is configured by default.
    engine=LocalEngine(sys.argv[1])
    result=engine.run(sys.argv[2],*sys.argv[3:],progress=lambda r:print(json.dumps(r),flush=True))
    print(json.dumps(vars(result)))
    raise SystemExit(result.exit_code)
