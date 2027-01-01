"""Original generated examples, never label these as reviewer or study results."""
from pathlib import Path
import numpy as np
import csv,hashlib,json,subprocess as sp,wave,random,statistics,sys,tempfile
from evaluation import metrics
from onsets import starts
lab=Path('research/lab/review30')
cli=Path('target/release/nospoil.exe')
def run(*args):
    r=sp.run([cli,*args],capture_output=True)
    if r.returncode:raise RuntimeError(json.loads(r.stderr)['error'])
    return [json.loads(s) for s in r.stdout.splitlines()]
def speech(i,part):
    with wave.open(str(lab/f'{i}-{part}.wav'),'rb') as f:
        assert f.getnchannels()==1 and f.getsampwidth()==2
        pcm=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')
        rate=f.getframerate()
    nz=np.flatnonzero(abs(pcm)>150)
    return rate,pcm[nz[0]:nz[-1]+1]
def stamp(ms):return f'00:00:{ms//1000:02},{ms%1000:03}'
def measure(rows):
    out={}
    for method in sorted({x['method'] for x in rows}):
        data=[r for r in rows if r['method']==method]
        m=metrics(data)
        out[method]={k:v for k,v in m.items() if k not in ['useful','incorrect_ordinary','delay_ms']}
        out[method]['count']=len(data)
    return out
def main():
    rows=list(csv.DictReader(Path('research/review30.tsv').open(encoding='utf8'),delimiter='\t'))
    assert len(rows)==30
    queue=[];observed=[];targets={}
    for i,r in enumerate(rows):
        key=hashlib.sha256(('review30.v1.'+str(i)).encode()).hexdigest()[:14]
        prior,left,right=[r[k] for k in ('prior','setup','answer')]
        group=int(r['group'])
        start=4000
        at=6800+group%4*210
        end=10300
        rate,a=speech(i,'prior')
        b=speech(i,'setup')[1]
        c=speech(i,'answer')[1]
        assert len(a)<3.3*rate and len(b)<2.5*rate and len(c)<2.5*rate
        audio=np.zeros(11*rate,dtype='<i2')
        for ms,segment in [(300,a),(start,b),(at,c)]:
            pos=round(ms*rate/1000)
            audio[pos:pos+len(segment)]=segment
        with wave.open(str(lab/(key+'.wav')),'wb') as f:
            f.setparams((1,2,rate,0,'NONE',''));f.writeframes(audio.tobytes())
        text=left+' '+right
        target=lab/(key+'.srt')
        src=f'1\n00:00:00,300 --> 00:00:03,900\n{prior}\n\n2\n{stamp(start)} --> {stamp(end)}\n{text}\n'.encode()
        target.write_bytes(src)
        queue.append(dict(id=key,scene=key,prior_dialogue=prior,text=text,edition='v1',language='en',source='private synthetic',processing=True,publication=False,**{f:None for f in 'label reason span break_range onset_ms speaker prior feasible access'.split()}))
        reveal=r['intent']!='ordinary'
        # The boundary is known from how the fixture was made. No human evidence.
        targets[key]=dict(script_intent=r['intent'],group=r['group'],inserted_ms=at,source_sha256=hashlib.sha256(src).hexdigest(),pcm_sha256=hashlib.sha256(audio).hexdigest())
        review=run('analyse',target)[1]['review']
        index=len(left.split())
        # Scan the audio independently of insertion time. The last detected speech group is a weak baseline.
        a16=np.interp(np.arange(11*16000)*rate/16000,np.arange(len(audio)),audio).astype('<i2')
        events=[s for s in starts(a16.tobytes()) if start+1000<=s<=end-1000]
        boundary=events[0] if len(events)==1 else None
        candidates={'source':None,'global':None,'punctuation':boundary if left[-1] in '?!.,' else None,'pause':boundary,
                    'line':boundary if left.split()[-1] in ('was','is') else None,
                    'context':boundary if review['word']==index else None,'script_oracle':at if reveal else None}
        for method,mark in candidates.items():
            edited=False;error=None;visible=start
            if method=='global':visible=start+500
            if mark is not None:
                with tempfile.TemporaryDirectory() as d:
                    project,out=Path(d)/'project.json',Path(d)/'copy.srt'
                    try:
                        run('project',target,project,'v1','en',f'2:{index}:{mark*1000}')
                        run('export',target,project,out)
                        decoded=run('inspect',out)
                        assert len(decoded)==4 and decoded[2]['start']==mark*1000
                        assert decoded[1]['end']==decoded[2]['start'] and right.encode() in out.read_bytes()
                        visible=mark;edited=True
                    except RuntimeError as exc:error=str(exc)
            assert target.read_bytes()==src
            observed.append(dict(id=key,method=method,reveal=reveal,eligible=reveal,onset_ms=at,visible_ms=visible,
                edited=edited or method=='global',correct=bool(edited and reveal and abs(visible-at)<=150),integrity=True,
                reason=error,rule=review['reason'],audio_events=events))
    assert len(observed)==210
    random.Random(6737).shuffle(queue)
    Path('research/review30-queue.jsonl').write_text(''.join(json.dumps(q)+'\n' for q in queue))
    Path('evidence/script-targets.json').write_text(json.dumps(targets,indent=2))
    Path('evidence/script-trials.jsonl').write_text(''.join(json.dumps(o)+'\n' for o in observed))
    report=dict(scope='scripted synthetic controls only',independent_labels=0,participants=0,qualifies=False,results=measure(observed))
    Path('evidence/script-comparison.json').write_text(json.dumps(report,indent=2))
    for name,x in report['results'].items():print(name,x)
if __name__=='__main__':main()
