"""Paired native read-speech evaluation of Telugu CTC. Aggregate errors, no transcript output."""
from slr66 import *
from multilingual import decode
import sherpa_onnx as so
folder=lab/'indic06'
def model():
    for f,d in [('model.int8.onnx','076cce7dfc7103d35776323c29cb13422be914d58018f625c08cbb0471683359'),('tokens.txt','02488cdcc1e893b392b1ba24f47508e7b7c64b117be249a0d09c5d8b65ecdfcb')]:
        assert hashlib.sha256((folder/f).read_bytes()).hexdigest()==d
    return so.OfflineRecognizer.from_nemo_ctc(model=str(folder/'model.int8.onnx'),tokens=str(folder/'tokens.txt'),num_threads=2)
def inference(m,x):
    s=m.create_stream()
    s.accept_waveform(16000,x.astype('float32')/32768.)
    m.decode_stream(s)
    return s.result
if __name__=='__main__':
    import numpy as np
    padding=int(sys.argv[1]) if len(sys.argv)>1 else 0
    m=model()
    rows=[]
    for f,ref in clips():
        x=decode(f)
        t=time.perf_counter()
        r=inference(m,np.pad(x,(padding,padding)))
        row=errors(ref,r.text)
        row.update(id=f.stem,seconds=len(x)/16000,elapsed=time.perf_counter()-t,tokens=len(r.tokens),times=len(r.timestamps),ordered=all(a<b for a,b in zip(r.timestamps,r.timestamps[1:])),last=max(r.timestamps,default=0))
        if not rows:print('metadata',len(r.tokens),r.timestamps[:3],len(x)/16000,row['last'],flush=True)
        rows.append(row)
        if len(rows)%20==0:print(len(rows),summary(rows),flush=True)
    info=summary(rows)
    print(info)
    Path('evidence/indic-06'+('-'+str(padding) if padding else '')+'.json').write_text(json.dumps(dict(summary=info,rows=rows),indent=1))
