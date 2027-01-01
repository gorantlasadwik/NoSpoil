"""Run the 78 prior mixed inputs, single-language controls and disjoint recombinations."""
from mixed_validation07 import *
from multilingual import paired_mixed,credible_switch
ctc=load(lab/'indic06')
def case(group,index,path,ref,old=None):
    try:
        words,meta=paired_mixed(path,te,en)
        x=decode(path)
        if meta['method']!='margin_consensus':
            words,_=refine_english(x,words,en)
        revised=bilingual(ctc,x,words)
        if not credible_switch(revised):raise ValueError("language_unconfirmed")
        assert all(0<=w.start<w.end<=len(x)/16000+.0001 for w in revised)
        assert all(a.end<=b.start for a,b in zip(revised,revised[1:]))
        assert [t for t in words if script(t.text)=='latin']==[t for t in revised if script(t.text)=='latin']
    except ValueError as e:
        if str(e)!='language_unconfirmed':raise
        revised=[];meta={'method':'abstain'}
    result=errors(ref,sentence(revised))
    if old:assert old['words']==result['words']
    print(json.dumps(dict(group=group,id=index,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
               method=meta['method'],previous=old,current=result)),flush=True)
if __name__=='__main__':
    pool=list(evaluate(validation))
    prev=json.loads(Path("evidence/mixed-validation-07.json").read_bytes())['cases']
    with TemporaryDirectory() as d:
        path=Path(d)/'mix.wav'
        for i in [10,11,20,22,9,24]+[j for j in range(30) if j not in (10,11,20,22,9,24)]:
            f,transcript=pool[i*len(pool)//30]
            ef=lab/'review30'/f'{i}-setup.wav'
            first,second=audio(f),audio(ef)
            a,b=transcript,english[i]['setup']
            if i%2:first,second,a,b=second,first,b,a
            pad=np.zeros(5600,dtype='<i2')
            pcm=np.concatenate((pad,first,np.zeros((0,40,80,160,400)[i%5]*16,dtype='<i2'),second,pad))
            with wave.open(str(path),'wb') as w:
                w.setparams((1,2,16000,0,'NONE',''));w.writeframes(pcm.tobytes())
            assert hashlib.sha256(path.read_bytes()).hexdigest()==prev[i]['sha256']
            case('additional',i,path,a+' '+b,prev[i]['after'])
            case('te_only',i,f,transcript)
            case('en_only',i,ef,english[i]['setup'])
        old=json.loads(Path('evidence/indic-mixed-07.json').read_bytes())
        for (group,p,ref),row in zip(inputs(),old,strict=True):
            assert row['id']==p.stem and row['group']==group
            case(group,p.stem,p,ref,row['after'])
        for i in range(20):
            f,te_text=pool[i*len(pool)//30+2]
            ef=lab/'review30'/f'{29-i}-prior.wav'
            xa,xb=audio(f),audio(ef)
            a,b=te_text,english[29-i]['prior']
            if i%2:xa,xb,a,b=xb,xa,b,a
            pcm=np.concatenate((pad,xa,np.zeros((0,60,120,240)[i%4]*16,dtype='<i2'),xb,pad))
            with wave.open(str(path),'wb') as w:
                w.setparams((1,2,16000,0,'NONE',''));w.writeframes(pcm.tobytes())
            case('extra',i,path,a+' '+b)
