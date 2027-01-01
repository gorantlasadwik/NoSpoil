"""Opt-in second opinion for Telugu drafts. No downloads or reference text at inference."""
from pathlib import Path
from importlib.metadata import version
from multilingual import Token,scripts
import hashlib,math
REV='638940e6fe0302e50042e865a26d5e45579ebce5'
SOURCE='csndhanasekar/sherpa-onnx-indicconformer-te-int8'
FILES={
 'model.int8.onnx':(137563720,'076cce7dfc7103d35776323c29cb13422be914d58018f625c08cbb0471683359'),
 'tokens.txt':(2963,'02488cdcc1e893b392b1ba24f47508e7b7c64b117be249a0d09c5d8b65ecdfcb')}
def verify(folder):
    if folder.is_symlink() or folder.is_junction():raise ValueError('linked_folder')
    for name,(n,sha) in FILES.items():
        p=folder/name
        if not p.is_file() or p.is_symlink() or p.stat().st_size!=n:raise ValueError('missing_model')
        with p.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=sha:raise ValueError('invalid_pack')
def load(folder):
    verify(folder)
    try:
        if version('sherpa-onnx')!='2.0.4' or version('sherpa-onnx-core')!='2.0.4':raise ValueError('runtime_revision')
        import sherpa_onnx
    except (ImportError,OSError) as e:raise ValueError('runtime_revision') from e
    return sherpa_onnx.OfflineRecognizer.from_nemo_ctc(model=str(folder/'model.int8.onnx'),tokens=str(folder/'tokens.txt'),num_threads=2)
def group(r,limit):
    if len(r.tokens)!=len(r.timestamps):return []
    out=[];boundary=True
    for token,stamp in zip(r.tokens,r.timestamps):
        if not math.isfinite(stamp) or not 0<=stamp<limit:return []
        if not token.strip():
            boundary=True
            continue
        if boundary or token.startswith(' '):out.append([token.strip(),stamp,stamp+.08])
        else:
            out[-1][0]+=token
            out[-1][2]=stamp+.08
        boundary=False
    if ''.join(w[0] for w in out)!=''.join(r.text.split()):return []
    return [Token(text,a,min(b,out[j+1][1] if j+1<len(out) else limit),False) for j,(text,a,b) in enumerate(out)]
def merge(primary,other):
    if not primary or not other or scripts(primary)!={'te'} or scripts(other)!={'te'}:return primary
    head=[w for w in primary if w.start<other[0].start-.2 and w.end<=other[0].start+.08]
    if not head or len(head)>3 or head[-1].text==other[0].text:return primary
    if head[-1].end>other[0].start:
        w=head[-1]
        head[-1]=Token(w.text,w.start,other[0].start,w.join)
    candidate=head+other
    if (any(w.start+.001>=w.end or not w.text.strip() or any(c in '<>\n\r' for c in w.text) for w in candidate)
        or any(a.end>b.start for a,b in zip(candidate,candidate[1:]))
        or abs(candidate[-1].end-primary[-1].end)>1.2):return primary
    # Keep the first decoder's word spacing and timings if both spellings agree.
    def compact(ws):return ''.join(ch for w in ws for ch in w.text if '\u0c00'<=ch<='\u0c7f')
    revised=stable(primary,candidate)
    # Limit CTC intervention to probable omissions. Short substitutions and
    # boundaries alone proved too ambiguous on paired Telugu development clips.
    if len(compact(revised)) < len(compact(primary))+3:return primary
    return revised
def stable(primary,second):
    if primary==second or not primary or not second:return primary
    def bare(s):return ''.join(c for c in s if '\u0c00'<=c<='\u0c7f')
    a=[bare(w.text) for w in primary]
    if any(not x for x in a):return second
    ret=[];i=0
    while i<len(second):
        w=second[i]
        t=bare(w.text)
        possible=[j for j,p in enumerate(primary) if min(w.end,p.end)>max(w.start,p.start)-.05]
        if ret and len(t)>=2 and bare(ret[-1].text).endswith(t) and t not in a and w.start-ret[-1].end<.16:
            i+=1;continue
        for j in possible:
            if t==a[j]:break
            # Rejoin inflections split into subwords, when spelling and acoustic times agree.
            if i+1<len(second) and t+bare(second[i+1].text)==a[j]:
                w=Token(primary[j].text,w.start,second[i+1].end,False)
                i+=1;break
            if (len(t)>=2 and a[j].startswith(t) and len(a[j])-len(t)<=2 and
                abs(w.start-primary[j].start)<.32 and abs(w.end-primary[j].end)<.38):
                w=Token(primary[j].text,w.start,w.end,False);break
        ret.append(w);i+=1
    return ret

def refine(model,x,words):
    """Decode in bounded windows, back off for mixed scripts or long continuous turns."""
    if not words:return words,0
    result=[];count=0;idx=0
    while idx<len(words):
        stop=idx+1
        while stop<len(words) and words[stop].start-words[stop-1].end<.8:stop+=1
        current=words[idx:stop]
        start=0 if not idx else max(words[idx-1].end,words[idx].start-.4)
        end=len(x)/16000 if stop==len(words) else min(words[stop].start,words[stop-1].end+.4)
        if end-start<=25 and scripts(current)=={'te'} and len(current)>1:
            a=max(0,round(start*16000));b=min(len(x),round(end*16000))
            if b-a>3200:
                s=model.create_stream()
                s.accept_waveform(16000,x[a:b].astype('float32')/32768.)
                model.decode_stream(s)
                other=[Token(w.text,w.start+a/16000,w.end+a/16000,w.join) for w in group(s.result,(b-a)/16000)]
                refined=merge(current,other)
                if refined is not current:
                    current=refined;count+=1
        result.extend(current)
        idx=stop
    if any(a.end>b.start for a,b in zip(result,result[1:])):return words,0
    return result,count

def bilingual(m,x,words):
    import itertools
    from multilingual import script
    out=[];a=0
    for kind,items in itertools.groupby(words,key=lambda w:script(w.text)):
        part=list(items)
        left_index=a;a+=len(part)
        if kind!='te' or len(part)<2:
            out.extend(part);continue
        b=a
        lo=max(words[left_index-1].end if left_index else 0,part[0].start-.35)
        hi=min(words[b].start if b<len(words) else len(x)/16000,part[-1].end+.35)
        left=round(lo*16000);right=round(hi*16000)
        start=left/16000
        local=[Token(w.text,w.start-start,w.end-start,w.join) for w in part]
        candidate,n=refine(m,x[left:right],local)
        if not n:
            out.extend(part);continue
        out.extend(Token(w.text,start+w.start,start+w.end,w.join) for w in candidate)
    if any(a.end>b.start for a,b in zip(out,out[1:])):return words
    if [w.text for w in out if script(w.text)=='latin']!=[w.text for w in words if script(w.text)=='latin']:return words
    return out
