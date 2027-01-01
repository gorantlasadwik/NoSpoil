"""Run inference without reference access. Use ten additional fixed 4 MiB ranges after development.
Reuse the previous groups to measure regressions. Retain per-clip error counts, no audio or words.
"""
from indic07 import *
from indic_release import extra
validation={
    "female.120000000": "5964f307698c255f08df53890d93b413541d71a7f40aadbb364814a0cd338fd8",
    "male.120000000": "c7a249b3e86eaac8b22b52b29acf623a7f078e6ea04a5d42b6f05b4442cc512d",
    "female.200000000": "ac695c74326b2f81b623d7968438b494fe452d51379be07de79c564905c0a7ac",
    "male.200000000": "3a9a8ab441e740df089188c33c59d9f59bb48ad0dca6687885ae05964bff0d0a",
    "female.280000000": "20b2d6405b950f2bf5b24607c9dc92639c7abc1782e1c831e59778c20d1a4cc5",
    "male.280000000": "78542cfec54d389419d0154eead8d5dbaf6eef9f7dd7efa537253f67b55545ea",
    "female.360000000": "72c06479848a5c2f163ace104f1fc9966d07fcc3df246e9206d74675861e80ad",
    "male.360000000": "8c2974856e8b2aa7041d41607a569bb17e34a5b60a9fa3e4fe4d5cfd33a69015",
    "female.440000000": "3b5eac14d48a42da4615022cc88247d3324a42fd5083221cae27c48bfa1aedca",
    "male.440000000": "ecc3280fbdc608467f9667b58d808de84fa5d9cf18b0005e53811deead86939b"
}
if __name__=="__main__":
    development=list(evaluate())
    groups={"original":list(clips()),"additional":list(extra()),"third":list(extra(True)), "development":development}
    seen={f.stem for cases in groups.values() for f,_ in cases}
    speakers={name.split('_')[1] for name in seen}
    validation_items=list(evaluate(validation))
    ids={f.stem for f,_ in validation_items}
    assert not ids&seen and len(ids)==len(validation_items)
    new={name.split('_')[1] for name in ids}
    print("validation clips",len(ids),"distinct speaker IDs",len(new),"previously seen",len(new&speakers),flush=True)
    model=indic.load(lab/'indic06')
    te=tinyasr.Model(pack(lab,'te'),vad=pack(lab,'vad'),offline=True,threads=1)
    result={"validation_speakers":len(new),"overlap_speakers":len(new&speakers),"independent_review":False}
    for group,inputs in {"validation":validation_items,**groups}.items():
        rows=[]
        for file,ref in inputs:
            t=time.perf_counter()
            x=decode(file)
            try:base,_=choose(file,te,'te')
            except ValueError as e:
                if str(e)!='language_unconfirmed':raise
                base=[]
            base_s=time.perf_counter()-t
            updated,count=indic.refine(model,x,base)
            total_s=time.perf_counter()-t
            assert all(0<=w.start<w.end<=len(x)/16000+.00001 for w in updated)
            assert all(a.end<=b.start for a,b in zip(updated,updated[1:]))
            rows.append(dict(file=file.stem,changed=count,before=errors(ref,sentence(base)),after=errors(ref,sentence(updated)),before_s=base_s,after_s=total_s,seconds=len(x)/16000))
        totals={v:summary([{**r[v],'elapsed':r[v+'_s'],'seconds':r['seconds']} for r in rows]) for v in ['before','after']}
        result[group]=dict(rows=rows,summary=totals)
        print(group,totals,flush=True)
        Path('evidence/indic-validation-07.json').write_text(json.dumps(result,indent=1))
