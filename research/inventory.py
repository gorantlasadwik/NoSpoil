import requests, json, concurrent.futures as cf, datetime, re
from pathlib import Path
repos="SubtitleEdit/subtitleedit smacke/ffsubsync jianfch/stable-ts m-bain/whisperX dkaraush/tinyasr ggml-org/whisper.cpp SYSTRAN/faster-whisper anomalyco/blood tauri-apps/tauri Sec-ant/subsync".split()
def inspect(repo):
    url='https://api.github.com/repos/'+repo
    row=dict(repo=repo,checked=datetime.datetime.now().astimezone().isoformat(),url=url)
    try:
        m=requests.get(url,timeout=20).json()
        import subprocess
        sha=subprocess.check_output(['git','ls-remote','https://github.com/'+repo+'.git','HEAD'],timeout=40).decode().split()[0]
        rev={'sha':sha,'commit':{'committer':{'date':None}}}
        row.update(hash=rev['sha'],date=rev['commit']['committer']['date'],fork=m['fork'],license=(m.get('license') or {}).get('spdx_id'))
        for key in ['license','readme']:
            for file in (['LICENSE','LICENSE.md','LICENSE.txt','LICENSE-MIT'] if key=='license' else ['README.md','readme.md','README.rst']):
                link=f'https://raw.githubusercontent.com/{repo}/{sha}/{file}'
                res=requests.get(link,timeout=20)
                if res.ok:break
            row[key+'_status']=res.status_code
            if res.ok:
                Path('research/lab',repo.split('/')[1]+'.'+key).write_bytes(res.content)
                row[key+'_url']=link
    except Exception as e:row['error']=str(e)[:130]
    return row
with cf.ThreadPoolExecutor(4) as pool:Path('research/inventory.json').write_text(json.dumps(list(pool.map(inspect,repos)),indent=2))
