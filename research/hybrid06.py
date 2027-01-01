"""Evaluate timed complementary recognition using audio only, never feed references to either model."""
from indic_eval import *
from multilingual import choose,Token
import tinyasr
def group(r,limit):
    out=[]
    for token,stamp in zip(r.tokens,r.timestamps):
        if not token.strip():continue
        if token.startswith(' ') or not out:out.append([token.strip(),stamp,stamp+.08])
        else:
            out[-1][0]+=token
            out[-1][2]=stamp+.08
    return [Token(text,a,min(b,out[j+1][1] if j+1<len(out) else limit),False) for j,(text,a,b) in enumerate(out)]
def merge(primary,other):
    if not primary or not other:return primary
    head=[w for w in primary if w.start<other[0].start-.2 and w.end<=other[0].start+.08]
    if not head or len(head)>3 or head[-1].text==other[0].text:return primary
    if head[-1].end>other[0].start:
        w=head[-1]
        head[-1]=Token(w.text,w.start,other[0].start,w.join)
    return head+other
def sentence(words):
    return ''.join((' ' if i and not w.join else '')+w.text for i,w in enumerate(words))
if __name__=='__main__':
    m=model()
    te=tinyasr.Model(pack(lab,'te'),vad=pack(lab,'vad'),offline=True,threads=1)
    rows=[]
    for f,ref in clips():
        x=decode(f)
        r=inference(m,x)
        z=group(r,len(x)/16000)
        w,_=choose(f,te,'te')
        merged=merge(w,z)
        row=dict(id=f.stem,primary=errors(ref,sentence(w)),merged=errors(ref,sentence(merged)),other=errors(ref,sentence(z)),changed=merged is not w)
        rows.append(row)
        if len(rows)%20==0:print(len(rows),sum(y['merged']['word_errors'] for y in rows),sum(y['primary']['word_errors'] for y in rows),flush=True)
    for key in ['primary','other','merged']:
        print(key,[sum(y[key][k] for y in rows) for k in ['words','word_errors','char_errors','exact']])
    Path('evidence/indic-hybrid.json').write_text(json.dumps(rows,indent=1))
