"""Compare single-pass and multi-rate medoid hypotheses. Training/evaluation controls only."""
from switch_eval import *
from multilingual import decode,Token,scripts
from slr66 import distance
def run(m,x,rate):
    positions=np.arange(0,len(x),rate)
    vals=np.interp(positions,np.arange(len(x)),x).astype('<f4')/32768.
    data=vals.tobytes()
    words=[Token(*w) for _,items in m._native.transcribe((data[i:i+64000] for i in range(0,len(data),64000)),*m._languages('te')) for w in items]
    return ''.join((' ' if i and not w.join else '')+w.text for i,w in enumerate(words))
def pick(lines):
    strings=[''.join(norm(text)) for text in lines]
    return min(range(len(lines)),key=lambda i:sum(distance(strings[i],s) for s in strings))
if __name__=='__main__':
    m=tinyasr.Model(pack(lab,'te'),vad=pack(lab,'vad'),offline=True,threads=1)
    out=[]
    for f,ref in list(clips())+[(lab/'te.wav','సాక్షి ఎవరు నా అక్క'),(lab/'mixed.wav','ఆ anonymous caller ఎవరో తెలుసా మన principal')]:
        x=decode(f)
        lines=[run(m,x,rate) for rate in [1,.96,1.04,.92,1.08]]
        lines+=[lines[pick(lines[:3])],lines[pick(lines)]]
        out.append(dict(id=f.stem,trials=[errors(ref,t) for t in lines]))
        if len(out)%15==0:print(len(out),flush=True)
    for i in range(7):
        rows=[r['trials'][i] for r in out[:-2]]
        print(i,[sum(row[k] for row in rows) for k in ['word_errors','char_errors','exact']])
    Path('evidence/te-consensus.json').write_text(json.dumps(out,indent=1))
