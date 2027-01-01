"""Check the two public Blender project subtitle archives for local QA only.
No caption text, translation or video goes in build proof.
"""
import concurrent.futures, hashlib, json, pathlib, urllib.request
base=pathlib.Path('research/lab/dialogue-open')
base.mkdir(parents=True,exist_ok=True)
langs={'en':'en','de':'de','es':'es','fr':'fr-orig','it':'it','nl':'nl','no':'no','ru':'ru','zh':'CH','zh-Hant':'CH-traditional','cs':'CZ','hr':'Croatian','da':'Dansk','el':'GK','he':'HE','hu':'HU','id':'Indonesian','ja':'JP','pl':'PL-please-review','pt':'PT-PT','pt-BR':'PT-BR','fa':'Persian'}
sources={('tos',k):f'https://download.blender.org/demo/movies/ToS/subtitles/TOS-{v}.srt' for k,v in langs.items()}
sources.update({('sintel',k):f'https://durian.blender.org/wp-content/content/subtitles/sintel_{k}.srt' for k in "en es fr de nl it pt pl ru".split()})
def read(entry):
    (movie,lang),url=entry
    file=base/(movie+'-'+lang+'.srt')
    try:
        if not file.is_file():
            with urllib.request.urlopen(url,timeout=15) as r:
                data=r.read(262145)
                if r.geturl().split('/')[2]!=url.split('/')[2] or b'->' not in data.replace(b'\0',b'') or len(data)>262144:
                    raise ValueError("bad response")
            file.write_bytes(data)
        data=file.read_bytes()
        return dict(work=movie,lang=lang,url=url,digest=hashlib.sha256(data).hexdigest(),size=len(data))
    except Exception as error:
        return dict(work=movie,lang=lang,url=url,error=type(error).__name__,status=getattr(error,'code',None))
if __name__=="__main__":
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        records=list(pool.map(read,sources.items()))
    (base/'manifest.json').write_text(json.dumps(records,indent=2),encoding="utf8")
    for row in records:
        print(row["work"],row["lang"],row.get("size") or row.get("error"),row.get('status',''))
