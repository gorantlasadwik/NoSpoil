"""Explicit lab acquisition only. No implicit download on playback."""
import hashlib,requests,json,concurrent.futures as cf
from pathlib import Path
lab=Path(__file__).parent/'lab'
def fetch(args):
    repo,rev,name,digest=args
    url=f'https://huggingface.co/{repo}/resolve/{rev}/{name}'
    dest=lab/name.split('/')[-1]
    if dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest()==digest:return
    r=requests.get(url,timeout=120)
    if not r.ok:raise RuntimeError((name,r.status_code))
    if hashlib.sha256(r.content).hexdigest()!=digest:raise ValueError(name)
    dest.write_bytes(r.content)
    print(name,len(r.content),digest,flush=True)
if __name__=='__main__':
    base=('TelegramMessenger/TinyASR','0b8ad96c026b90e3d47e20fa2b3d7b0c87a68239')
    with cf.ThreadPoolExecutor(2) as pool:
        list(pool.map(fetch,[(*base,'models/en-ru-uk.tzf.gz','5215d4e6c90b9c119f1267862d83833ba5b6ea9c28c5df4ebefe4265e26f2f53'),(*base,'models/ta-te-kn-ml.tzf.gz','650a602c38c3472f0edc7aed79419fa059dc1b8887dc2e49e2333503add04853')]))
