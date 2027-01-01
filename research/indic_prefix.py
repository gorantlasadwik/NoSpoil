"""Test whether conditioning on a copy of the first second recovers missing CTC openings."""
from indic_eval import *
import numpy as np
def replay(m,x):
    # First 1.6 s, then 400 ms of silence. Keep predictions on original time only.
    pre=np.concatenate([x[:25600],np.zeros(6400,dtype=x.dtype)])
    r=inference(m,np.concatenate([pre,x]))
    return ''.join(token for token,stamp in zip(r.tokens,r.timestamps) if stamp>=len(pre)/16000).strip()
if __name__=='__main__':
    m=model()
    rows=[]
    for f,ref in clips():
        x=decode(f)
        t=time.perf_counter()
        text=replay(m,x)
        row=errors(ref,text)
        row.update(id=f.stem,seconds=len(x)/16000,elapsed=time.perf_counter()-t)
        rows.append(row)
        if len(rows)%10==0:print(len(rows),summary(rows),flush=True)
        if len(rows)==10 and sum(r['exact'] for r in rows)==0:break
    info=summary(rows)
    print(info)
    Path('evidence/indic-prefix-06.json').write_text(json.dumps(dict(summary=info,rows=rows),indent=1))
