"""Opt-in TinyASR research worker. No automatic edits or media access from a website."""
from pathlib import Path
import argparse,hashlib,json,os,tempfile,sys
PACKS={'en':('en-ru-uk.tzf.gz','5215d4e6c90b9c119f1267862d83833ba5b6ea9c28c5df4ebefe4265e26f2f53'),
       'te':('ta-te-kn-ml.tzf.gz','650a602c38c3472f0edc7aed79419fa059dc1b8887dc2e49e2333503add04853'),
       'vad':('vad.gz','4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13')}
CATALOG=json.loads(Path(__file__).with_name('speech-packs.json').read_bytes())
LANGUAGES={**CATALOG['names'],'mixed':'Telugu + English'}
for filename,(size,sha) in CATALOG['files'].items():
    for code in filename.split('.')[0].split('-'):
        if code not in PACKS or code not in ('te','en') and filename.startswith(code+'.'):
            PACKS[code]=(filename,sha)
def optional_english(root):
    if not root or not (root/PACKS['en'][0]).exists():return None
    from tinyasr import Model
    return Model(pack(root,'en'),vad=pack(root,'vad'),offline=True,threads=1)

def pack(root,key):
    name,digest=PACKS[key]
    path=root/name
    if not path.is_file() or path.is_symlink() or path.stat().st_size>40000000:raise ValueError('missing_model')
    if hashlib.sha256(path.read_bytes()).hexdigest()!=digest:raise ValueError('invalid_pack')
    return path
def timecode(t):
    ms=(t+500)//1000
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
def commit(out,data):
    with tempfile.NamedTemporaryFile(dir=out.parent,delete=False,suffix='.part') as f:
        temp=Path(f.name)
        try:
            f.write(data.encode('utf8'));f.flush();os.fsync(f.fileno());f.close()
            os.link(temp,out)
        finally:
            f.close();temp.unlink(missing_ok=True)
def transcribe(args):
    from importlib.metadata import version
    if version("tinyasr")!="0.3.0":raise ValueError("runtime_revision")
    from tinyasr import Model
    if not args.media.is_file() or args.media.stat().st_size>256*1024**2:raise ValueError('input_limit')
    dest=args.output
    words_path=dest.with_suffix('.words.json')
    if not dest.name.endswith('.draft.srt') or dest.exists() or words_path.exists():raise ValueError('collision_or_draft_suffix')
    key='te' if args.lang=='mixed' else args.lang
    m=Model(pack(args.packs,key),vad=pack(args.packs,'vad'),offline=True,threads=1)
    import av
    with args.media.open('rb') as f,av.open(f,options={'protocol_whitelist':'pipe'}) as c:
        if not c.duration or c.duration>180*av.time_base:raise ValueError('duration_limit')
    recognition=None
    indic_path=getattr(args,'indic_packs',None)
    if indic_path and args.lang not in ('te','mixed'):raise ValueError('language_unconfirmed')
    if key not in m.languages:raise ValueError('language_unconfirmed')
    if key=='te':
        from multilingual import choose,script
        if args.lang=='mixed':
            from multilingual import paired_mixed
            second=optional_english(getattr(args,'english_packs',None) or args.packs)
            tokens,recognition=paired_mixed(args.media,m,second)
        else:
            tokens,recognition=choose(args.media,m,args.lang)
        if indic_path and args.lang=='te':
            import indic
            from multilingual import decode
            tokens,count=indic.refine(indic.load(indic_path),decode(args.media),tokens)
            recognition.update(indic_revision=indic.REV,indic_regions=count,timing='unverified_ctc_peaks')
        if args.lang=='mixed':
            from multilingual import refine_english,decode
            if second and recognition['method']!='margin_consensus':
                tokens,count=refine_english(decode(args.media),tokens,second)
                recognition.update(english_pack=PACKS['en'][1],english_regions=count)
            if indic_path:
                import indic
                if second is None:raise ValueError('missing_model')
                updated=indic.bilingual(indic.load(indic_path),decode(args.media),tokens)
                recognition.update(indic_revision=indic.REV,indic_regions=int(updated!=tokens),timing='unverified_ctc_peaks')
                tokens=updated
            from multilingual import credible_switch
            if not credible_switch(tokens):raise ValueError('language_unconfirmed')
            if second:recognition['english_pack']=PACKS['en'][1]
    else:
        tokens=m.transcribe(args.media,language=args.lang).words
        if key=='en' and not tokens:
            from multilingual import decode,retry_short_stream,script
            tokens=retry_short_stream(m,decode(args.media))
            if tokens:recognition=dict(method='two_stream_offsets',review_required=True)
    if key not in ('te','en'):
        from multilingual import script
        recognition=dict(method='whole',review_required=True,language_selected=key)
    if not tokens:raise ValueError('weak_alignment')
    words=[];groups=[];part='';start=end=0
    for w in tokens:
        a,b=round(w.start*1e6),round(w.end*1e6)
        if a<end or b<=a or timecode(a)==timecode(b) or b>180000000 or any(c in w.text for c in '\n\r<>'):raise ValueError('timing_conflict')
        if part and (a-end>900000 or len(part)+len(w.text)>40 or part.endswith(('.','?','!'))):
            groups.append((start,end,part));part=''
        if not part:start=a
        part+=(' ' if part and not w.join else '')+w.text
        words.append(dict(token=w.text,start=a,end=b,uncertainty=None,confidence=None,provider='tinyasr+indic-ctc' if indic_path and recognition['indic_regions'] else 'tinyasr-0.3.0'))
        if recognition:words[-1]['script']=script(w.text)
        end=b
    groups.append((start,end,part))
    data=''.join(f'{i}\n{timecode(a)} --> {timecode(b)}\n{line}\n\n' for i,(a,b,line) in enumerate(groups,1))
    meta=dict(version=1,draft=True,language=args.lang,pack=PACKS[key][1],original_digest=hashlib.sha256(data.encode()).hexdigest(),words=words,corrections=[])
    if recognition:meta['recognition']=recognition
    commit(words_path,json.dumps(meta,ensure_ascii=False,indent=2))
    commit(dest,data)
    print(json.dumps(dict(state='draft',cues=len(groups),words=len(words))))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('media',type=Path);parser.add_argument('output',type=Path)
    parser.add_argument('--lang',choices=sorted(LANGUAGES),required=True)
    parser.add_argument('--packs',type=Path,required=True)
    parser.add_argument('--english-packs',type=Path)
    parser.add_argument('--indic-packs',type=Path,help='Telugu or mixed, optional second decoder for draft review')
    args=parser.parse_args()
    try:transcribe(args)
    except Exception as e:
        why=str(e) if isinstance(e,ValueError) and str(e) in ('missing_model','invalid_pack','weak_alignment','input_limit','duration_limit','collision_or_draft_suffix','runtime_revision','timing_conflict','select_one_audio_track','language_unconfirmed','fragmented_audio') else 'worker_failure'
        print(json.dumps(dict(error=why,action='Keep Original or select a verified local transcript.')),file=sys.stderr)
        sys.exit(1)
