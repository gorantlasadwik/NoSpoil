"""Diagnostic for question shortcuts. No weights exported, annotations or tuning on control rows."""
from pair_encoder import *
from challenge import controls
from precision import cases
from contextlib import contextmanager
# Add synthetic nonanswers to each training question. No held-out prompt is augmented.
negative=[
    "Sorry, I missed that.", "Can we discuss this later?", "I can't be sure.",
    "It's been a while.", "Ask me again tomorrow.", "It was ages ago.",
    "It was a difficult conversation.", "I wish I could remember.",
    "That's all I know.", "We were busy.", "It is a mystery.",
    "The answer is complicated.", "I haven't a clue.", "We should leave."]
@contextmanager
def augment(ids,enabled):
    keys=[]
    try:
        if enabled:
            for i,k in enumerate(sorted(z for z in ids if targets[z]['script_intent']!='ordinary')):
                key='negative-'+k
                queue[key]=dict(prior_dialogue=queue[k]['prior_dialogue'],text=negative[i%len(negative)])
                targets[key]=dict(script_intent='ordinary')
                keys.append(key)
        yield ids+keys
    finally:
        for key in keys:del queue[key],targets[key]

samples=controls+[(q,a) for q,a,w in cases if w is None]
assert not set(negative)&{a for q,a in samples}
scope=json.loads((base/'detection-context.json').read_bytes())['8']['rows']
scope=[r['actual'] for r in scope if r['id'].startswith('control-')]
scope+=[r['word'] for r in json.loads((base/'precision-revised.json').read_bytes())['rows'] if r['expected'] is None]
assert len(scope)==len(samples)==45
output={}
for enabled in [False,True]:
    predictions=[]
    for fold,g in enumerate(sorted({r['group'] for r in targets.values()})):
        train=sorted(k for k in targets if targets[k]['group']!=g)
        test=sorted(set(targets)-set(train))
        with augment(train,enabled) as ids:
            assert not {queue[k]['text'] for k in test}&{queue[k]['text'] for k in ids}
            pred,*_=fit(ids,test,True,9021+fold)
        for k,scores in zip(test,pred):
            predictions.append(dict(id=k,label=targets[k]['script_intent'],prediction=classes[int(scores.argmax())],
                rule_eligible=proposals[k]['review']['word'] is not None))
    with augment(sorted(queue),enabled) as ids:
        _,_,forward,vocab=fit(ids,None,True,135)
    x=[np.stack([encode(r[i],vocab) for r in samples]) for i in [0,1]]
    raw=forward(*x)[0].argmax(axis=1)
    report=dict(first24_nonordinary=int((raw[:24]!=0).sum()),next21_nonordinary=int((raw[24:]!=0).sum()),
        after_scope=sum(int(i!=0 and w!=None) for i,w in zip(raw,scope)),
        paired_positive_candidates=sum(r['label']!='ordinary' and r['prediction']!='ordinary' and r['rule_eligible'] for r in predictions),
        paired_ordinary_candidates=sum(r['label']=='ordinary' and r['prediction']!='ordinary' and r['rule_eligible'] for r in predictions))
    print(enabled,report)
    output['augmented' if enabled else 'original']=dict(summary=report,controls=raw.tolist(),paired=predictions)
assert output['original']['summary']['first24_nonordinary']==24
(base/'selective.json').write_text(json.dumps(dict(models=output,qualified=False,human_rows=0),indent=2))
