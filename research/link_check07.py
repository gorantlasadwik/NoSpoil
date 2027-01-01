"""Check availability of the public G0 references. No authentication or content storage."""
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
from urllib.parse import urlparse
import re,sys,json,datetime,time
if sys.argv[1:]!=['--public-references']:sys.exit('Use --public-references to request the 43 public links in research/sources.md')
links=re.findall(r'^- (S\d+) .*?\]\((https://[^)]+)\)',Path('research/sources.md').read_text('utf8'),re.M)
assert len(links)==43
records=[]
for key,url in links:
    result=dict(id=key,url=url,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'))
    try:
        with urlopen(Request(url,headers={'User-Agent':'NoSpoil/0.7.0 (public reference availability check)'}),timeout=10) as res:
            result.update(code=res.status,final_host=urlparse(res.url).hostname,kind=res.headers.get_content_type(),nonempty=bool(res.read(32)))
    except HTTPError as e:result.update(code=e.code)
    except (URLError,OSError) as e:result.update(error=type(e).__name__)
    records.append(result)
    time.sleep(.3)
print(len(records),'references',sum(r.get('nonempty',False) for r in records),'nonempty responses')
Path('evidence/references-07.json').write_bytes(json.dumps(records,indent=2).encode())
