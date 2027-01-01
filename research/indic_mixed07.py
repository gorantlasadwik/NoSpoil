"""Paired regression, re-evaluate only uninterrupted Telugu portions and never drop an English word."""
from dual_eval import *
from multilingual import Token,script
import indic,itertools
from indic import bilingual
if __name__=='__main__':
    m=indic.load(lab/'indic06')
    rows=[]
    for group,path,ref in inputs():
        try:
            w,meta=choose(path,te,'mixed')
            x=decode(path)
            w,_=refine_english(x,w,en)
            after=bilingual(m,x,w)
            assert all(0<=t.start<t.end<=len(x)/16000+.00001 for t in after)
            assert all(a.end<=b.start for a,b in zip(after,after[1:]))
            assert [t for t in w if script(t.text)=='latin']==[t for t in after if script(t.text)=='latin']
        except ValueError as e:
            if str(e)!='language_unconfirmed':raise
            w=after=[];meta={'warnings':['unconfirmed']}
        rows.append(dict(group=group,warnings=meta['warnings'],id=path.stem,before=errors(ref,sentence(w)),after=errors(ref,sentence(after))))
        if len(rows)%24==0:
            for version in ['before','after']:
                print(group,version,[sum(r[version][k] for r in rows[-24:]) for k in ['words','word_errors','char_errors','exact','empty']],flush=True)
    Path('evidence/indic-mixed-07.json').write_text(json.dumps(rows,indent=1))
