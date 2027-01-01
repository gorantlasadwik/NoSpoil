"""New splices for testing script persistence, short gaps and false switches.
The test supplies only audio to the inference methods. Never log text or audio.
"""
from indic_validation07 import validation, evaluate
from dual_eval import *
from multilingual import script
from indic import load,bilingual
from tempfile import TemporaryDirectory

def measure(path,ref,ctc):
    start=time.perf_counter()
    try:
        words,detail=choose(path,te,'mixed')
        x=decode(path)
        words,n=refine_english(x,words,en)
        adjusted=bilingual(ctc,x,words)
        assert all(0<=w.start<w.end<=len(x)/16000+.0001 for w in adjusted)
        assert all(a.end<=b.start for a,b in zip(adjusted,adjusted[1:]))
        assert [t for t in words if script(t.text)=='latin']==[t for t in adjusted if script(t.text)=='latin']
    except ValueError as e:
        if str(e)!='language_unconfirmed':raise
        words=adjusted=[]
        detail={'method':'abstain','warnings':['unconfirmed']}
    return dict(before=errors(ref,sentence(words)),after=errors(ref,sentence(adjusted)),
                method=detail['method'],warnings=detail['warnings'],seconds=time.perf_counter()-start)

def main():
    pool=list(evaluate(validation))
    assert len(pool)==172
    ctc=load(lab/'indic06')
    rows=[]
    with TemporaryDirectory() as d:
        path=Path(d)/'mix.wav'
        for i in range(30):
            f,transcript=pool[i*len(pool)//30]
            english_file=lab/'review30'/f'{i}-setup.wav'
            line=english[i]['setup']
            first,second=audio(f),audio(english_file)
            a,b=transcript,line
            if i%2:first,second,a,b=second,first,b,a
            gap=(0,40,80,160,400)[i%5]
            pad=np.zeros(5600,dtype='<i2')
            pcm=np.concatenate((pad,first,np.zeros(gap*16,dtype='<i2'),second,pad))
            with wave.open(str(path),'wb') as w:
                w.setparams((1,2,16000,0,'NONE',''));w.writeframes(pcm.tobytes())
            r=measure(path,a+' '+b,ctc)
            r.update(id=i,te=f.stem,gap_ms=gap,first='en' if i%2 else 'te',sha256=hashlib.sha256(path.read_bytes()).hexdigest())
            for kind,source,ref in [('te',f,transcript),('en',english_file,line)]:
                control=measure(source,ref,ctc)
                r[kind+'_only']=dict(method=control['method'],warnings=control['warnings'],returned_mixed_draft=not control['after']['empty'])
            rows.append(r)
            if len(rows)%5==0:print('completed',len(rows),flush=True)
    report={'cases':rows,'script_controls':{lang:sum(x[lang+'_only']['returned_mixed_draft'] for x in rows) for lang in ['te','en']}}
    for label in ('before','after'):
        report[label]={key:sum(x[label][key] for x in rows) for key in rows[0][label]}
    print({k:v for k,v in report.items() if k!='cases'})
    Path('evidence/mixed-validation-07.json').write_bytes(json.dumps(report,indent=2).encode())
if __name__=='__main__':main()
