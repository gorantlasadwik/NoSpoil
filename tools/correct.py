"""Apply explicit cue corrections to a local TinyASR draft. No inference."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from draft import commit, timecode, PACKS, LANGUAGES

def digest(data):
    return hashlib.sha256(data).hexdigest()

def read(path):
    if not path.is_file() or path.is_symlink() or path.stat().st_size > 8*1024**2:
        raise ValueError("invalid_input")
    return path.read_bytes()

def stamp(value):
    if not re.fullmatch(r"\d\d:[0-5]\d:[0-5]\d,\d{3}", value):
        raise ValueError("bad_time")
    h,m,s,ms=map(int,re.split("[:,]",value))
    return (((60*h+m)*60+s)*1000+ms)*1000

def revise(src,plan,out):
    if not src.name.endswith('.draft.srt') or not out.name.endswith('.draft.srt'):
        raise ValueError("use_draft_suffix")
    dest=out.with_suffix('.words.json')
    if out.exists() or dest.exists():
        raise ValueError("collision")
    data=read(src)
    meta=json.loads(read(src.with_suffix('.words.json')))
    request=json.loads(read(plan))
    current=digest(data)
    if (meta.get('version')!=1 or meta.get('draft') is not True or
        meta.get('language') not in LANGUAGES or meta.get('pack')!=PACKS['te' if meta['language']=='mixed' else meta['language']][1] or
        meta.get('current_digest',meta.get('original_digest'))!=current or
        request.get('digest')!=current or request.get('version')!=1):
        raise ValueError("stale_draft")
    changes=request['changes']
    if not changes or not isinstance(changes,dict):
        raise ValueError("missing_changes")
    blocks=data.decode('utf8').rstrip('\n').split('\n\n')
    rows=[]
    end=0
    for n,block in enumerate(blocks,1):
        index,timing,text=block.split('\n')
        if index!=str(n):
            raise ValueError("cue_order")
        a,b=map(stamp,timing.split(' --> '))
        patch=changes.get(index,{})
        if not isinstance(patch,dict) or set(patch)-{'text','start','end'}:
            raise ValueError("unsupported_edit")
        a=patch.get('start',a)
        b=patch.get('end',b)
        text=patch.get('text',text)
        if (type(a)!=int or type(b)!=int or a%1000 or b%1000 or
            a<end or a>=b or b>180000000):
            raise ValueError("timing_conflict")
        if not text.strip() or len(text)>500 or any(ord(c)<32 or c in '<>\u2028\u2029' for c in text):
            raise ValueError("unsafe_text")
        rows.append(f'{index}\n{timecode(a)} --> {timecode(b)}\n{text}\n\n')
        end=b
    if set(changes)-{str(i+1) for i in range(len(rows))}:
        raise ValueError("unknown_cue")
    updated=''.join(rows)
    new=digest(updated.encode('utf8'))
    if current==new:
        raise ValueError("no_changes")
    meta['corrections'].append(dict(before=current,after=new,changes=changes))
    meta['current_digest']=new
    meta['word_times_current']=False
    meta['review_required']=True
    commit(dest,json.dumps(meta,ensure_ascii=False,indent=2))
    commit(out,updated)
    return dict(changed=len(changes),revision=len(meta['corrections']),draft=True,review_required=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for arg in ['draft','plan','output']:
        parser.add_argument(arg,type=Path)
    args=parser.parse_args()
    try:
        print(json.dumps(revise(args.draft,args.plan,args.output)))
    except Exception as exc:
        known={'collision','timing_conflict','stale_draft','use_draft_suffix','unknown_cue','unsafe_text','no_changes'}
        print(json.dumps(dict(error=str(exc) if str(exc) in known else 'bad_correction',action='Check the draft, its words file and the cue numbers. Use a new output name.')),file=sys.stderr)
        sys.exit(1)
