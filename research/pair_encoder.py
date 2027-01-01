"""Small contextual classifier diagnostic. Only author intent is available.
No incremental reveal model, threshold tuning, participant claims or saved weights.
"""
from pathlib import Path
import json,csv,re
import numpy as np
from evaluation import classification
classes=['ordinary','comic','dramatic']
base=Path('evidence')
queue={r['id']:r for r in map(json.loads,Path('research/review30-queue.jsonl').read_text('utf8').splitlines())}
targets=json.loads((base/'script-targets.json').read_bytes())
proposals={r['id']:r for r in map(json.loads,(base/'detection-predictions.jsonl').read_text().splitlines())}
scripts=list(csv.DictReader(Path('research/review30.tsv').open(encoding='utf8'),delimiter='\t'))
expected={(r['group'],r['intent']):len(r['setup'].split()) for r in scripts}
assert set(queue)==set(targets)==set(proposals) and len(queue)==30

def encode(s,vocab):
    tokens=re.findall(r"[a-z']+|[?.!]",s.lower())
    bag=np.zeros(len(vocab))
    for t in tokens:
        if t in vocab:bag[vocab[t]]+=1
    return bag/max(1,np.linalg.norm(bag))

def fit(train,test,context,seed,strip=False):
    # Shared learned 12-dimensional projection of question and answer,
    # followed by pair-specific interactions. No test vocabulary fitting.
    vocab=sorted({t for k in train for field in (('prior_dialogue','text') if context else ('text',))
                   for t in re.findall(r"[a-z']+|[?.!]",queue[k][field].lower())})
    index={w:i for i,w in enumerate(vocab)}
    def inputs(ids):
        right=np.stack([encode(queue[k]['text'],index) for k in ids])
        left=np.stack([encode(queue[k]['prior_dialogue'].rstrip('?.!') if strip else queue[k]['prior_dialogue'],index) for k in ids]) if context else np.zeros_like(right)
        return left,right
    y=np.eye(3)[[classes.index(targets[k]['script_intent']) for k in train]]
    rng=np.random.default_rng(seed)
    weights=[rng.normal(0,.16,(len(index),12)),rng.normal(0,.15,(36,3)),np.zeros((1,3))]
    def forward(a,b):
        w,u,c=weights
        x,z=np.tanh(a@w),np.tanh(b@w)
        v=np.hstack((x,z,x*z))
        logits=v@u+c
        ex=np.exp(logits-logits.max(axis=1,keepdims=True))
        return ex/ex.sum(axis=1,keepdims=True),x,z,v
    a,b=inputs(train)
    for _ in range(180):
        pred,x,z,v=forward(a,b)
        error=(pred-y)/len(train)
        dx,dz,product=np.split(error@weights[1].T,3,axis=1)
        grad=a.T@((dx+product*z)*(1-x*x))+b.T@((dz+product*x)*(1-z*z))
        gradients=[grad,v.T@error,error.sum(axis=0,keepdims=True)]
        for w,g in zip(weights,gradients):w-=.45*(g+.004*w)
    return (forward(*inputs(test))[0] if test else None),sum(w.size for w in weights),forward,index

def run(context,strip=False):
    out=[];params=[]
    for fold,group in enumerate(sorted({r['group'] for r in targets.values()})):
        train=sorted(k for k in targets if targets[k]['group']!=group)
        test=sorted(set(targets)-set(train))
        assert len(train)==28 and len(test)==2
        assert not {queue[k]['text'] for k in train}&{queue[k]['text'] for k in test}
        predictions,size,_,_=fit(train,test,context,9021+fold,strip)
        params.append(size)
        if not context:assert np.array_equal(predictions[0],predictions[1])
        for k,scores in zip(test,predictions):
            label=targets[k]['script_intent']
            proposal=proposals[k]
            out.append(dict(id=k,group=group,label=label,prediction=classes[int(np.argmax(scores))],
                probabilities=dict(zip(classes,map(float,scores))),word=expected[group,label],
                predicted_word=proposal['review']['word'],timing_us=proposal['estimated_us']))
    report=classification(out)
    report['parameters_range']=[min(params),max(params)]
    report['correct_pairs']=sum(all(z['prediction']==z['label'] for z in out if z['group']==g) for g in {r['group'] for r in out})
    return out,report
if __name__=='__main__':
    data=dict(experimental=True,training='author intent only',human_examples=0,qualified=False,folds=15,models={})
    for model in ('line','context','context_plain'):
        rows,report=run(model!='line',model=='context_plain')
        (base/f'encoder-{model}.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
        data['models'][model]=report
        print(model,report)
    # Stress the learned scores with unrelated replies to real question forms.
    from challenge import controls
    _,_,forward,vocab=fit(sorted(queue),None,True,135)
    a,b=[np.stack([encode(r[i],vocab) for r in controls]) for i in [0,1]]
    raw=forward(a,b)[0]
    data['unrelated_replies']=dict(total=len(raw),nonordinary=int((raw.argmax(axis=1)!=0).sum()))
    print(data['unrelated_replies'])
    (base/'encoder.json').write_text(json.dumps(data,indent=2))
