"""Offline Indic draft helpers. Recognised words are provisional and never authorize edits."""
from dataclasses import dataclass
import unicodedata
@dataclass(frozen=True)
class Token:
    text:str
    start:float
    end:float
    join:bool

def script(text):
    te=any('\u0c00'<=c<='\u0c7f' for c in text)
    latin=any('LATIN' in unicodedata.name(c,'') for c in text)
    if te and latin:return 'mixed'
    if te:return 'te'
    if latin:return 'latin'
    for char in text:
        if char.isalpha():
            label=unicodedata.name(char,'').partition(' ')[0].lower()
            if label:return 'han' if label=='cjk' else label
    return 'other'

def decode(path):
    import av
    import numpy as np
    resampler=av.AudioResampler(format='s16',layout='mono',rate=16000)
    buf=bytearray()
    with path.open('rb') as source,av.open(source,options={'protocol_whitelist':'pipe'}) as container:
        if len(container.streams.audio)!=1:raise ValueError('select_one_audio_track')
        if not container.duration or container.duration>180*av.time_base:raise ValueError('duration_limit')
        origin=(container.start_time or 0)/av.time_base
        for f in container.decode(audio=0):
            if f.is_corrupt:raise ValueError('timing_conflict')
            if f.pts is not None:
                t=float(f.pts*f.time_base)-origin
                if abs(t-len(buf)/32000)>.08:raise ValueError('timing_conflict')
            for out in resampler.resample(f):
                buf.extend(memoryview(out.planes[0])[:out.samples*2])
                if len(buf)>180*32000:raise ValueError('duration_limit')
        for out in resampler.resample(None):buf.extend(memoryview(out.planes[0])[:out.samples*2])
    if len(buf)>180*32000:raise ValueError('duration_limit')
    return np.frombuffer(buf,dtype='<i2')

def windows(x,minimum=12):
    """Find sustained pauses without a transcript or known switch points."""
    import numpy as np
    if len(x)<4800:return []
    levels=x[:len(x)//160*160].reshape(-1,160).astype('f').std(axis=1)
    floor,peak=np.percentile(levels,[10,98])
    if peak<8:return []
    cut=max(5,min(floor*1.35+peak*.012,peak*.09))
    active=np.flatnonzero(levels>cut)
    if not len(active):return []
    points=[0]
    for i in np.flatnonzero(np.diff(active)>=minimum):
        a,b=active[i],active[i+1]
        middle=int((a+b+1)//2)*160
        if a*160-points[-1]>=9600 and (active[-1]-b)*160>=9600:
            points.append(middle)
    points.append(len(x))
    if len(points)>121:raise ValueError('fragmented_audio')
    return list(zip(points,points[1:]))

def isolate(model,x,lang='te',minimum=12,*,regions=None):
    import numpy as np
    # TinyASR 0.3.0 file decoder accepts an iterator of mono float32 PCM.
    # Preserve the same interface in memory so cancellation cannot leave audio behind.
    languages,detector=model._languages(lang)
    result=[]
    gaps=[]
    for a,b in windows(x,minimum) if regions is None else regions:
        block=(x[a:b].astype('<f4')/32768.).tobytes()+bytes(32000)
        chunks=(block[i:i+64000] for i in range(0,len(block),64000))
        words=[Token(*w) for code,items in model._native.transcribe(chunks,languages,detector) for w in items]
        if not words:
            gaps.append([a*1000000//16000,b*1000000//16000])
        for w in words:
            start=max(a/16000,a/16000+w.start)
            end=min(b/16000,a/16000+w.end)
            if round(start*1000)>=round(end*1000):
                gaps.append([a*1000000//16000,b*1000000//16000])
                continue
            result.append(Token(w.text,start,end,w.join and w is not words[0]))
    return result,gaps
def scripts(words):
    return {s for w in words for s in (['te','latin'] if script(w.text)=='mixed' else [script(w.text)]) if s!='other'}
def mixed_regions(model,x):
    """Retry only unresolved material. Avoid repeating identical partitions.
    A very short gap is only considered on short clips with sustained script runs.
    """
    plans=set()
    attempts=0
    for minimum in (12,6,4):
        if minimum==4 and len(x)>30*16000:continue
        try:bounds=tuple(windows(x,minimum))
        except ValueError as e:
            if str(e)=='fragmented_audio':break
            raise
        if not bounds or bounds in plans:continue
        plans.add(bounds)
        words,gaps=isolate(model,x,minimum=minimum)
        attempts+=1
        if gaps or not {'te','latin'}<=scripts(words):continue
        if minimum==4:
            kinds=[script(w.text) for w in words]
            if not all(any(a==b==k for a,b in zip(kinds,kinds[1:])) for k in ('te','latin')):continue
            if any(a.end>b.start for a,b in zip(words,words[1:])):continue
        return words,attempts,minimum
    # A split inside one phrase can lose a word. Retry a single script
    # boundary only when the short-gap decoder heard both scripts.
    if len(x)<=30*16000 and plans:
        tight=max(plans,key=len)
        if 3<=len(tight)<=6 and gaps and {'te','latin'}<=scripts(words):
            latin=[t.text for t in words if script(t.text)=='latin']
            if len(latin)<2:return [],attempts,None
            cuts=[left for left,_ in tight[1:] if min(left,len(x)-left)>=9600]
            for cut in cuts:
                parts,missing=isolate(model,x,regions=((0,cut),(cut,len(x))))
                attempts+=1
                if missing or len(parts)<4:continue
                first=[t for t in parts if t.end<=cut/16000]
                second=parts[len(first):]
                if min(len(first),len(second))<2:continue
                if {frozenset(scripts(part)) for part in (first,second)}!={frozenset(['te']),frozenset(['latin'])}:continue
                if latin!=[t.text for t in parts if script(t.text)=='latin']:continue
                if any(a.end>b.start for a,b in zip(parts,parts[1:])):continue
                return parts,attempts,'joined'
    return [],attempts,None


def credible_switch(words):
    """A Latin loan, acronym or suffix inside a Telugu phrase is weak evidence."""
    import itertools
    runs=[(kind,list(group)) for kind,group in itertools.groupby(words,key=lambda w:script(w.text))
          if kind in ('te','latin')]
    if not any(kind=='te' for kind,_ in runs):return False
    for i,(kind,part) in enumerate(runs):
        if kind!='latin':continue
        lexical=[w for w in part if any(c.isalpha() for c in w.text)]
        if len(lexical)<2:continue
        # A short embedded term followed immediately by a Telugu case marker
        # may be a transcription choice within one Telugu utterance.
        if i and i+1<len(runs) and len(lexical)<=2:
            following=runs[i+1][1][0]
            if following.start-part[-1].end<.16 and following.text.strip('.,?!') in (
                    'లో','కు','తో','ని','కి','గా','పై','ను','లు','లొ','లోని'):
                continue
        return True
    return False


def recover_switch(x,primary,english):
    """Look only in an uncovered margin. Require matching independent decodes.

    Do not translate or replace an existing Telugu word. Require timestamps
    consistent with the source and abstain when either edge is ambiguous.
    """
    import numpy as np
    if not primary or len(x)>30*16000 or scripts(primary)!={'te'}:return []
    if any(a.end>b.start for a,b in zip(primary,primary[1:])):return []
    def key(w):
        return ''.join(c for c in w.text.casefold() if c.isalpha())
    proposals=[]
    for head in (False,True):
        lo,hi=(0,primary[0].start) if head else (primary[-1].end,len(x)/16000)
        if not .55<=hi-lo<=8:continue
        # Do not let priming silence become a real word.
        span=x[round(lo*16000):round(hi*16000)]
        if len(span)<3200 or np.count_nonzero(np.abs(span.astype('i4'))>128)<1200:continue
        variants=[]
        for delta in (0,.10,-.08):
            a=0 if head else max(0,round((lo-delta)*16000))
            b=min(len(x),round((hi+delta)*16000)) if head else len(x)
            signal=np.pad(x[a:b],(5600,8000))
            heard,missing=isolate(english,signal,'en',regions=[(0,len(signal))])
            if missing or scripts(heard)!={'latin'}:continue
            shift=a/16000-.35
            ws=[Token(w.text,max(lo,w.start+shift),min(hi,w.end+shift),w.join) for w in heard
                if w.start+shift>=lo-.06 and w.end+shift<=hi+.06]
            if not 2<=len(ws)<=16 or any(not key(w) or w.start+.01>=w.end for w in ws):continue
            if any(l.end>r.start for l,r in zip(ws,ws[1:])):continue
            if len(set(map(key,ws)))<2:continue
            for prev in variants:
                # A boundary consonant sometimes adds a spurious leading word.
                n=min(len(prev),len(ws))
                if abs(len(ws)-len(prev))>1:continue
                left,right=(prev[:n],ws[:n]) if head else (prev[-n:],ws[-n:])
                if not all(key(l)==key(r) and max(abs(l.start-r.start),abs(l.end-r.end))<=.20
                           for l,r in zip(left,right)):continue
                proposals.append(left+list(primary) if head else list(primary)+left)
                break
            else:
                variants.append(ws)
                continue
            break
    return proposals[0] if len(proposals)==1 else []


def recover_early_boundary(x, primary, english, telugu):
    """Retry a short opening swallowed by a Telugu first-word timestamp.

    Require a unique nearby pause, identical Telugu and digit content on
    the other side and consistent English across two onset offsets.
    Never infer an edit or a verified onset from these draft boundaries.
    """
    import numpy as np
    if (len(primary) < 2 or len(x) > 30*16000 or
            not .3 <= primary[0].start <= 3 or scripts(primary) != {'te'}):
        return []
    if any(a.end > b.start for a, b in zip(primary, primary[1:])):
        return []
    try:
        cuts = {left for width in (4, 6, 12) for left, _ in windows(x, width)
                if .02 < left/16000 - primary[0].start <= .24 and left/16000 + .04 <= primary[0].end}
    except ValueError as exc:
        if str(exc) == 'fragmented_audio':
            return []
        raise
    if len(cuts) != 1:
        return []
    cut = cuts.pop()
    boundary = cut/16000
    active = np.flatnonzero(np.abs(x[:cut].astype('i4')) > 128)
    if len(active) < 1200 or active[0] < 480:
        return []
    def shifted(model, lang, samples, lead, lo, hi):
        audio = np.pad(samples, (lead, 8000))
        words, gaps = isolate(model, audio, lang, regions=[(0, len(audio))])
        if gaps or len(words) < 2:
            return []
        out = []
        for w in words:
            a, b = lo + w.start - lead/16000, lo + w.end - lead/16000
            if a < lo-.12 or b > hi+.06 or max(lo, a)+.01 >= min(hi, b):
                return []
            out.append(Token(w.text, max(lo, a), min(hi, b), w.join))
        if any(a.end > b.start for a, b in zip(out, out[1:])):
            return []
        return out
    tail = shifted(telugu, 'te', x[cut:], 5600, boundary, len(x)/16000)
    def content(words):
        return ''.join(c for w in words for c in w.text
                       if c.isalnum() or unicodedata.category(c).startswith('M'))
    if (scripts(tail) != {'te'} or content(tail) != content(primary) or
            tail[0].text != primary[0].text or abs(tail[-1].end-primary[-1].end) > .35):
        return []
    # Leading silence can attract the first word's timestamp even when
    # both decodes agree. Anchor two starts just before the first activity.
    starts = (int(active[0])-320, int(active[0])-480)
    heads = [shifted(english, 'en', x[a:cut], 0, a/16000, boundary) for a in starts]
    for head in heads:
        for w in head:
            lo = np.searchsorted(active, round(w.start*16000))
            if lo == len(active) or active[lo] >= round(w.end*16000):
                return []
    first, second = heads
    def keys(words):
        return [''.join(c for c in w.text.casefold() if c.isalpha()) for w in words]
    tokens = keys(first)
    if (not 2 <= len(first) <= 8 or not all(tokens) or len(set(tokens)) < 2 or
            tokens != keys(second) or any(scripts(h) != {'latin'} for h in heads)):
        return []
    if any(max(abs(a.start-b.start), abs(a.end-b.end)) > .12 for a, b in zip(first, second)):
        return []
    # The second decode is a cross-check. Preserve the original spelling,
    # punctuation and digit groups even if the decoder reformats a number.
    w = primary[0]
    return first + [Token(w.text, boundary, w.end, False)] + list(primary[1:])


def paired_mixed(path,te,english):
    try:
        return choose(path,te,'mixed')
    except ValueError as exc:
        if str(exc)!='language_unconfirmed' or english is None:raise
        x=decode(path)
        primary=te.transcribe(path,language='te').words
        result=recover_switch(x,primary,english)
        warnings=['unverified_language_boundary']
        if not result:
            result=recover_early_boundary(x,primary,english,te)
            warnings.append('rechecked_opening')
        if not result or not credible_switch(result):raise
        return result,dict(method='margin_consensus',review_required=True,
                           warnings=warnings)

def choose(path,model,mode):
    """Compare full recognition with an independent pass over speech regions."""
    x=decode(path)
    initial=model.transcribe(path,language='te').words
    expected={'te','latin'} if mode=='mixed' else {'te'}
    first=scripts(initial)
    attempts=1
    chosen=initial
    method='whole'
    warnings=[]
    if not expected<=first:
        if mode=='mixed':
            parts,n,width=mixed_regions(model,x)
            attempts+=n
            gaps=not parts
            if width==4:warnings.append('short_gap_review')
            if width=='joined':warnings.append('merged_region_review')
        else:
            parts,gaps=isolate(model,x)
            attempts+=1
        if not gaps and expected<=scripts(parts):
            chosen=parts
            method='isolated'
        else:
            warnings.append('script_missing')
    if not expected<=scripts(chosen) or mode=='mixed' and not credible_switch(chosen):raise ValueError('language_unconfirmed')
    return chosen,dict(method=method,passes=attempts,review_required=True,warnings=warnings)


def span_review(meta,plan):
    """Compare declared, complete phrases to uncorrected draft words. No timing authority."""
    from draft import PACKS
    if (meta.get('version')!=1 or meta.get('draft') is not True or meta.get('language') not in ('te','mixed') or
        meta.get('pack')!=PACKS['te'][1] or meta.get('corrections')!=[] or
        meta.get('word_times_current') is False or plan.get('version')!=1):
        raise ValueError('stale_draft')
    words=meta['words']
    if not 0<len(words)<=3000:raise ValueError('word_limit')
    end=0
    runs=[]
    for i,w in enumerate(words):
        if not (type(w['start']) is type(w['end']) is int and end<=w['start']<w['end']<=180000000):
            raise ValueError('timing_conflict')
        end=w['end']
        s=script(w['token'])
        if not runs or runs[-1]['script']!=s:
            runs.append(dict(first=i,stop=i+1,script=s,language='te' if s=='te' else 'und'))
        else:runs[-1]['stop']=i+1
    # Normalize canonical forms and sentence punctuation only. Preserve internal
    # abbreviation marks, Telugu vowel signs, accents, inflection and word order.
    def norm(text):
        return unicodedata.normalize('NFC',text).casefold().strip(' \t.,?!…“”"‘’।')
    def tokens(text):
        if not isinstance(text,str) or len(text)>4096:raise ValueError('invalid_phrase')
        return [norm(t) for t in text.split()]
    def locate(source,phrase):
        if not phrase or not all(phrase):raise ValueError('invalid_phrase')
        hits=[i for i in range(len(source)-len(phrase)+1) if source[i:i+len(phrase)]==phrase]
        return hits[0] if len(hits)==1 else None
    def decline(why):
        return dict(version=1,automatic=False,review_required=True,decision='keep_source',reason=why,runs=runs)
    heard=[norm(w['token']) for w in words]
    phrase=tokens(plan['spoken_phrase'])
    start=locate(heard,phrase)
    if start is None:return decline('missing_or_repeated_phrase')
    stop=start+len(phrase)
    if any(b['start']-a['end']>900000 for a,b in zip(words[start:stop],words[start+1:stop])):
        return decline('discontinuous_phrase')
    if start and heard[start-1] in ('dr','mr','mrs','ms','sri','శ్రీ','mana','మన','not','never'):
        return decline('incomplete_phrase')
    if stop<len(words) and heard[stop] in ('గారు','garu'):return decline('incomplete_phrase')
    target=tokens(plan['caption'])
    answer=tokens(plan['written_phrase'])
    index=locate(target,answer)
    if index is None:return decline('missing_or_repeated_translation')
    if index==0:return decline('answer_first')
    if target[index-1] in ('dr','mr','mrs','ms','sri','శ్రీ','mana','మన','not','never'):
        return decline('incomplete_translation')
    if index+len(answer)<len(target) and target[index+len(answer)] in ('గారు','garu'):
        return decline('incomplete_translation')
    prior=tokens(plan['prior'])
    if any(prior[i:i+len(answer)]==answer for i in range(len(prior))):
        return decline('prior_disclosure')
    if phrase!=answer and plan.get('bilingual_mapping_reviewed') is not True:
        return decline('unverified_mapping')
    return dict(version=1,automatic=False,review_required=True,decision='listen_and_compare',runs=runs,
                spoken=[start,stop],written=[index,index+len(answer)],listen_us=[words[start]['start'],words[stop-1]['end']])

if __name__=='__main__':
    from pathlib import Path
    from correct import read,digest
    import json,argparse,sys
    p=argparse.ArgumentParser(description='Local draft phrase review. Never writes or approves edits.')
    p.add_argument('draft',type=Path)
    p.add_argument('plan',type=Path)
    args=p.parse_args()
    try:
        meta=json.loads(read(args.draft.with_suffix('.words.json')))
        plan=json.loads(read(args.plan))
        if meta['original_digest']!=digest(read(args.draft)) or plan['digest']!=meta['original_digest']:
            raise ValueError('stale_draft')
        print(json.dumps(span_review(meta,plan)))
    except (TypeError,KeyError,AttributeError,OSError,ValueError,RecursionError):
        print(json.dumps(dict(error='invalid_or_stale_input',automatic=False,decision='keep_source')),file=sys.stderr)
        sys.exit(1)

def lexical_agreement(left,right):
    from difflib import SequenceMatcher
    def clean(words):
        return ''.join(c for w in words for c in w.text.casefold() if c.isalpha())
    return SequenceMatcher(None,clean(left),clean(right),autojunk=False).ratio()

def refine_english(x,words,english):
    """Only re-decode runs independently identified as Latin. Preserve other tokens."""
    import itertools
    updated=[]
    changed=0
    for latin,group in itertools.groupby(words,key=lambda w:script(w.text)=='latin'):
        part=list(group)
        if not latin or len(part)<2 or part[-1].end-part[0].start>28:
            updated.extend(part);continue
        # Pad either side with actual audio. Do not let replacement timestamps
        # cross the neighboring non-Latin phrase.
        left=updated[-1].end if updated else 0
        a=max(0,int(max(left,part[0].start-.22)*16000))
        b=min(len(x),int((part[-1].end+.35)*16000))
        block=(x[a:b].astype('<f4')/32768.).tobytes()+bytes(16000)
        chunks=(block[i:i+64000] for i in range(0,len(block),64000))
        raw=[Token(*w) for _,items in english._native.transcribe(chunks,*english._languages('en')) for w in items]
        candidate=[Token(w.text,a/16000+w.start,min(b/16000,a/16000+w.end),w.join and i>0) for i,w in enumerate(raw)]
        if (candidate and scripts(candidate)=={'latin'} and abs(len(candidate)-len(part))<=2 and
            lexical_agreement(part,candidate)>=.66 and all(w.start+.001<w.end for w in candidate)):
            updated.extend(candidate);changed+=1
        else:updated.extend(part)
    if any(a.end>b.start for a,b in zip(updated,updated[1:])):return words,0
    return updated,changed

def retry_short_stream(model,x):
    """One short silent-file fallback, requiring stable content across two stream offsets."""
    if len(x)>30*16000 or len(x)<3200 or not x.any():return []
    results=[]
    import tinyasr
    for pad in (0,1):
        pcm=bytes(pad*32000)+x.tobytes()+bytes(64000)
        words=[]
        def collect(events):
            for event in events:
                if isinstance(event,tinyasr.Commit):
                    for token in event.words:
                        words.append(Token(token.text,token.start-pad,token.end-pad,token.join))
        with model.stream(language='en') as stream:
            for i in range(0,len(pcm),3200):collect(stream.push(pcm[i:i+3200]))
            collect(stream.finish())
        if not words or scripts(words)!={'latin'}:return []
        if any(not 0<=w.start<w.end<=len(x)/16000 for w in words):return []
        if any(a.end>b.start for a,b in zip(words,words[1:])):return []
        results.append(words)
    a,b=results
    if len(a)!=len(b) or any(x.text!=y.text or x.join!=y.join or abs(x.start-y.start)>.16 or abs(x.end-y.end)>.2 for x,y in zip(a,b)):return []
    return a
