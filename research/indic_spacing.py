"""Private hypothesis comparison. The cache is excluded from the source bundle."""
from indic_release import *
from multilingual import Token
def scores():
    model=indic.load(lab/'indic06')
    te=tinyasr.Model(pack(lab,'te'),vad=pack(lab,'vad'),offline=True,threads=1)
    for group,entries in [('original',clips()),('additional',extra())]:
        for f,ref in entries:
            t,_=choose(f,te,'te')
            x=decode(f)
            # Cache pre-spacing hypotheses for paired analysis.
            normal=indic.stable
            try:
                indic.stable=lambda primary,candidate:candidate
                alt,n=indic.refine(model,x,t)
            finally:indic.stable=normal
            serialize=lambda ws:[[w.text,w.start,w.end,w.join] for w in ws]
            yield dict(id=f.stem,group=group,base=serialize(t),ctc=serialize(alt))
def records():
    refs={p.stem:r for p,r in list(clips())+list(extra())}
    for row in (lab/'indic06'/'private.jsonl').read_text().splitlines():
        item=json.loads(row)
        yield item['group'],refs[item['id']],[Token(*w) for w in item['base']],[Token(*w) for w in item['ctc']]
if __name__=='__main__':
    with (lab/'indic06'/'private.jsonl').open('w') as out:
        for i,record in enumerate(scores()):
            print(json.dumps(record),file=out,flush=True)
            if i%25==0:print(i,flush=True)
