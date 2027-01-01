"""Explicit acquisition and immutable local installations for opt-in speech experiments only."""
from pathlib import Path
import json,os,sys,argparse,tempfile,hashlib,platform
from draft import PACKS,pack,LANGUAGES,CATALOG
REVISION='0b8ad96c026b90e3d47e20fa2b3d7b0c87a68239'
def destination(root,language):
    if language not in LANGUAGES or language=='mixed':raise ValueError('unsupported_language')
    return root/(language+'-'+REVISION)
def inspect(root,lang):
    folder=destination(root,lang)
    if folder.is_symlink() or folder.is_junction():raise ValueError('linked_folder')
    result=dict(language=lang,source='TelegramMessenger/TinyASR',revision=REVISION,license='Apache-2.0 weights',
                vad='Silero VAD 6.3, separate review required',device=platform.machine(),
                qualification='CPU trial only, no automatic use',installed=folder.exists(),files=[])
    for key in [lang,'vad']:
        name,sha=PACKS[key]
        item=dict(name=name,sha256=sha)
        if folder.exists():item['verified_bytes']=pack(folder,key).stat().st_size
        result['files'].append(item)
    return result
def install(root,lang,source):
    folder=destination(root,lang)
    if folder.exists():
        inspect(root,lang)
        for key in (lang,'vad'):pack(source,key)
        return 'already_verified'
    root.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=root) as d:
        stage=Path(d)
        for key in (lang,'vad'):
            src=pack(source,key)
            with src.open('rb') as f,(stage/src.name).open('xb') as out:
                for _ in range(41):
                    b=f.read(1024*1024)
                    if not b:break
                    out.write(b)
                out.flush();os.fsync(out.fileno())
            pack(stage,key)
        if folder.exists():raise ValueError('conflict')
        stage.rename(folder)
    return 'installed'
def remove(root,lang):
    folder=destination(root,lang)
    info=inspect(root,lang)
    if not info['installed']:return 'absent'
    if {p.name for p in folder.iterdir()}!={x['name'] for x in info['files']}:raise ValueError('unmanaged_files')
    for item in info['files']:(folder/item['name']).unlink()
    folder.rmdir()
    return 'removed'
def fetch(root,lang):
    """Only the explicit CLI fetch command connects to the model repository."""
    import urllib.request
    if inspect(root,lang)['installed']:return 'already_verified'
    class HTTPS(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,req,fp,code,msg,headers,newurl):
            if not newurl.startswith('https://'):raise ValueError('insecure_redirect')
            return super().redirect_request(req,fp,code,msg,headers,newurl)
    from http.client import HTTPException
    opener=urllib.request.build_opener(HTTPS())
    with tempfile.TemporaryDirectory() as tmp:
        stage=Path(tmp)
        for key in (lang,'vad'):
            name,_=PACKS[key]
            remote,size=('silero_vad.onnx.gz',1936861) if key=='vad' else (name,CATALOG['files'][name][0])
            url='https://huggingface.co/TelegramMessenger/TinyASR/resolve/'+REVISION+'/models/'+remote
            try:
                with opener.open(url,timeout=45) as f,(stage/name).open('xb') as out:
                    remaining=size
                    while remaining:
                        block=f.read(min(remaining,262144))
                        if not block:raise ValueError('short_download')
                        out.write(block)
                        remaining-=len(block)
                    if f.read(1):raise ValueError('long_download')
            except (OSError,HTTPException) as e:raise ValueError('download_failed') from e
            pack(stage,key)
        return install(root,lang,stage)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('operation',choices=('install','remove','status','fetch'),help='Only fetch contacts Hugging Face to download verified weights and VAD')
    parser.add_argument('root',type=Path)
    parser.add_argument('lang',choices=sorted(set(LANGUAGES)-{'mixed'}))
    parser.add_argument('--from-folder',type=Path)
    args=parser.parse_args()
    try:
        if args.operation=='fetch':fetch(args.root,args.lang)
        if args.operation=='install':
            if not args.from_folder:parser.error('Select --from-folder')
            install(args.root,args.lang,args.from_folder)
        if args.operation=='remove':remove(args.root,args.lang)
        print(json.dumps(inspect(args.root,args.lang)))
    except (OSError,ValueError) as e:
        print(json.dumps(dict(error=str(e) if isinstance(e,ValueError) else 'storage',action='Keep the last verified pack. Inspect local source and permissions.')),file=sys.stderr)
        sys.exit(1)
