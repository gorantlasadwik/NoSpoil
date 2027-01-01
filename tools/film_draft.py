"""Explicit transcription of authorized local files, including long recordings."""
from pathlib import Path
from importlib.metadata import version
import argparse,sys,json,hashlib
from draft import pack,PACKS,timecode,commit,LANGUAGES,optional_english
from multilingual import Token,script,scripts,credible_switch,recover_switch,recover_early_boundary
RATE=16000
def blocks(chunks):
    """Stay near 90 seconds. Prefer a 240 ms quiet interval before each boundary."""
    import numpy as np
    pending=bytearray()
    offset=0
    for chunk in chunks:
        pending.extend(chunk)
        while len(pending)>=96*RATE*4:
            pcm=np.frombuffer(pending,dtype='<f4',count=96*RATE).copy()
            levels=pcm[84*RATE:].reshape(-1,320).std(axis=1)
            cost=np.convolve(levels,np.ones(12)/12,mode='valid')
            cut=int(84*RATE+(int(np.argmin(cost))+6)*320)
            yield offset,pcm[:cut],bool(cost.min()>.004)
            del pending[:cut*4]
            offset+=cut
    if pending:yield offset,np.frombuffer(bytes(pending),dtype='<f4'),False

def recognize(model,pcm,mode):
    import numpy as np
    lang='te' if mode=='mixed' else mode
    parts=(pcm[i:i+RATE].tobytes() for i in range(0,len(pcm),RATE))
    words=[Token(*w) for code,items in model._native.transcribe(parts,*model._languages(lang)) for w in items]
    if mode=='mixed' and not {'te','latin'}<=scripts(words):
        try:
            samples=np.clip(pcm*32768,-32768,32767).astype('<i2')
            from multilingual import mixed_regions
            separated,_,width=mixed_regions(model,samples)
            if separated:return separated,{4:'short_gap_review','joined':'merged_region_review'}.get(width,'isolated')
        except ValueError as exc:
            if str(exc)!='fragmented_audio':raise
    return words,'whole'

def generate(media,dest,packs,mode,indic_packs=None):
    if version('tinyasr')!='0.3.0':raise ValueError('runtime_revision')
    import av,tinyasr
    from tinyasr import _audio
    if not media.is_file() or media.is_symlink() or str(media.resolve()).startswith('\\\\'):raise ValueError('use_local_file')
    side=dest.with_suffix('.words.json')
    if not dest.name.endswith('.draft.srt') or dest.exists() or side.exists():raise ValueError('fresh_draft_required')
    before=media.stat()
    with media.open('rb') as f,av.open(f,options={'protocol_whitelist':'pipe'}) as c:
        if len(c.streams.audio)!=1:raise ValueError('select_one_audio_track')
        audio=c.streams.audio[0]
        origin=(c.start_time or 0)/av.time_base
        start=float(audio.start_time*audio.time_base) if audio.start_time is not None else origin
        if abs(start-origin)>.02:raise ValueError('clock_offset')
    key='te' if mode=='mixed' else mode
    model=tinyasr.Model(pack(packs,key),vad=pack(packs,'vad'),offline=True,threads=1)
    if key not in model.languages:raise ValueError('language_unconfirmed')
    import indic
    if indic_packs and mode not in ('te','mixed'):raise ValueError('language_unconfirmed')
    ctc=indic.load(indic_packs) if indic_packs else None
    second=optional_english(packs) if mode=='mixed' else None
    if mode=='mixed' and ctc and second is None:raise ValueError('missing_model')
    tokens=[];groups=[];regions=[];seen=set();end=0
    for offset,pcm,uncertain in blocks(_audio.chunks(media)):
        if offset+len(pcm)>=360000*RATE:raise ValueError('duration_limit')
        heard,method=recognize(model,pcm,mode) if pcm.any() else ([], 'digital_silence')
        if second and scripts(heard)=={'te'} and len(pcm)<=30*RATE:
            import numpy as np
            samples=np.clip(pcm*32768,-32768,32767).astype('<i2')
            margin=recover_switch(samples,heard,second)
            if margin:
                heard,method=margin,'margin_consensus'
            else:
                opening=recover_early_boundary(samples,heard,second,model)
                if opening:heard,method=opening,'rechecked_opening'
        if second and method not in ('margin_consensus','rechecked_opening') and {'te','latin'}<=scripts(heard):
            from multilingual import refine_english
            import numpy as np
            heard,count=refine_english(np.clip(pcm*32768,-32768,32767).astype('<i2'),heard,second)
            if count:method+='_dual'
        if ctc and heard:
            import numpy as np
            samples=np.clip(pcm*32768,-32768,32767).astype('<i2')
            if mode=='mixed':
                updated=indic.bilingual(ctc,samples,heard)
                count=int(updated!=heard)
                heard=updated
            else:heard,count=indic.refine(ctc,samples,heard)
            if count:method+='_indic'
        seen.update(scripts(heard))
        regions.append(dict(start=round(offset*1e6/RATE),end=round((offset+len(pcm))*1e6/RATE),
            words=len(heard),method=method,review_cut=uncertain))
        line=''
        for w in heard:
            a=round((offset/RATE+w.start)*1e6)
            b=min(regions[-1]['end'],round((offset/RATE+w.end)*1e6))
            if a<end or b<=a or timecode(a)==timecode(b):raise ValueError('timing_conflict')
            if not w.text.strip() or any(ord(c)<32 or c in '<>\u2028\u2029' for c in w.text):raise ValueError('unsafe_text')
            if line and (a-end>900000 or len(line)+len(w.text)>40 or line.endswith(('.','?','!'))):
                groups.append((begin,end,line));line=''
            if not line:begin=a
            line+=(' ' if line and not w.join else '')+w.text
            tokens.append(dict(token=w.text,start=a,end=b,script=script(w.text),provider='tinyasr+indic-ctc' if method.endswith('_indic') else 'tinyasr-0.3.0',confidence=None,uncertainty=None))
            end=b
            if len(tokens)>200000:raise ValueError('word_limit')
        if line:groups.append((begin,end,line))
        print(json.dumps(dict(state='review_required',seconds=regions[-1]['end']//1000000,words=len(heard))),flush=True)
    after=media.stat()
    if (before.st_ino,before.st_size,before.st_mtime_ns)!=(after.st_ino,after.st_size,after.st_mtime_ns):raise ValueError('changed_media')
    if not tokens or not {'en':{'latin'},'te':{'te'},'mixed':{'latin','te'}}.get(mode,set())<=seen:raise ValueError('language_unconfirmed')
    if mode=='mixed' and not credible_switch(Token(t['token'],t['start']/1e6,t['end']/1e6,False) for t in tokens):
        raise ValueError('language_unconfirmed')
    data=''.join(f'{i}\n{timecode(a)} --> {timecode(b)}\n{t}\n\n' for i,(a,b,t) in enumerate(groups,1))
    if len(data.encode())>8388608:raise ValueError('track_limit')
    meta=dict(version=1,draft=True,language=mode,pack=PACKS[key][1],corrections=[],review_required=True,
              original_digest=hashlib.sha256(data.encode()).hexdigest(),words=tokens,regions=regions)
    if ctc:meta["indic_revision"]=indic.REV
    if second:meta['english_pack']=PACKS['en'][1]
    commit(side,json.dumps(meta,ensure_ascii=False,separators=(',',':')))
    commit(dest,data)
    return dict(state='draft',cues=len(groups),regions=len(regions),silent_or_missed=sum(not r['words'] for r in regions))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('media',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--lang',required=True,choices=sorted(LANGUAGES));p.add_argument('--packs',type=Path,required=True)
    p.add_argument('--indic-packs',type=Path,help='Optional Telugu or mixed CTC second pass')
    a=p.parse_args()
    try:print(json.dumps(generate(a.media,a.output,a.packs,a.lang,a.indic_packs)))
    except Exception as exc:
        known={'clock_offset','runtime_revision','select_one_audio_track','use_local_file','changed_media','fresh_draft_required',
               'unsafe_text','timing_conflict','missing_model','invalid_pack','language_unconfirmed','word_limit','track_limit','duration_limit'}
        print(json.dumps(dict(error=str(exc) if str(exc) in known else 'decode_or_storage',action='Keep Original. Use one local audio track and a new draft name.')),file=sys.stderr)
        sys.exit(1)
