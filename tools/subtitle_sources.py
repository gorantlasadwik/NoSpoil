"""Optional local subtitle broker. No login, persistent cache, playback clock or arbitrary URLs."""
import argparse,json,os,re,struct,sys,unicodedata
from urllib.request import Request,build_opener,HTTPRedirectHandler
from urllib.parse import urlsplit,urlencode,quote,urljoin
from urllib.error import HTTPError
from pathlib import Path
UA='NoSpoil v0.8.0'
WM='https://commons.wikimedia.org/w/api.php'
IA='https://archive.org'
OS='https://api.opensubtitles.com/api/v1/'
SS='https://api.subsource.net/api/v1/'
class Refusal(Exception):pass
def allowed(url,domain):
    u=urlsplit(url)
    return (u.scheme=='https' and not u.username and not u.password and u.port in (None,443)
        and u.hostname and (u.hostname==domain or u.hostname.endswith('.'+domain)))
class Redirect(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        # API credentials must never accompany a file link or a redirect.
        if not allowed(req.full_url,'archive.org') or not allowed(newurl,'archive.org'):
            raise Refusal('redirect_declined')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
def fetch(url,body=None,*,api=False,raw=False,archive=False):
    headers={'User-Agent':UA,'Accept':'text/plain, application/x-subrip, */*' if raw else 'application/json'}
    if api=='subsource':
        key=os.environ.get('SUBSOURCE_API_KEY','').strip()
        if not key:raise Refusal('subsource_key_required')
        if not url.startswith(SS):raise Refusal('bad_destination')
        headers['X-API-Key']=key
    elif api:
        key=os.environ.get('OPENSUBTITLES_API_KEY','').strip()
        if not key:raise Refusal('api_key_required')
        if not url.startswith(OS):raise Refusal('bad_destination')
        headers['Api-Key']=key
    data=None
    if body is not None:
        headers['Content-Type']='application/json';data=json.dumps(body).encode()
    try:
        with build_opener(Redirect()).open(Request(url,data=data,headers=headers),timeout=12) as f:
            payload=f.read(2097153)
    except HTTPError as ex:
        raise Refusal({401:'api_access_declined',403:'access_declined',404:'no_match',406:'quota_reached',429:'rate_limited'}.get(ex.code,'source_unavailable')) from None
    if len(payload)>2097152:raise Refusal('response_too_large')
    if archive:return single_srt(payload)
    return payload.decode('utf-8-sig') if raw else json.loads(payload)
def single_srt(data):
    import zipfile,io
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        items=[f for f in z.infolist() if not f.is_dir() and f.filename.lower().endswith('.srt')]
        if len(z.infolist())>32 or len(items)!=1 or not 0<items[0].file_size<=800000:
            raise Refusal('archive_edition_unclear')
        # Never extract a path. Only the bounded subtitle bytes are used.
        with z.open(items[0]) as stream:
            text=stream.read(800001)
            if len(text)>800000:raise Refusal('invalid_or_large_track')
            return text.decode('utf-8-sig')
def title(value):
    if not isinstance(value,str) or not 1<=len(value.strip())<=140:raise Refusal('invalid_title')
    cleaned=''.join(c if c.isalnum() or unicodedata.category(c).startswith('M') or c in " '-." else ' ' for c in value)
    text=' '.join(cleaned.split())
    if not any(c.isalnum() for c in text):raise Refusal('invalid_title')
    return text
def options(provider,q,lang):
    if provider=='commons':
        url=WM+'?'+urlencode(dict(action='query',list='search',srnamespace=102,srsearch=q+' intitle:'+lang+'.srt',srprop='size',srlimit=12,format='json',formatversion=2))
        for item in fetch(url)['query']['search']:
            name=item['title']
            if q.casefold() in name.casefold().replace('_',' ') and name.startswith('TimedText:') and name.lower().endswith('.'+lang+'.srt'):
                yield str(int(item['pageid'])),name[10:],'https://commons.wikimedia.org/wiki/'+quote(name)
    elif provider=='archive':
        query='mediatype:movies AND title:"'+q+'" AND licenseurl:* AND format:"SubRip"'
        url=IA+'/advancedsearch.php?'+urlencode({'q':query,'fl[]':['identifier','title','licenseurl'],'rows':8,'output':'json'},doseq=True)
        for item in fetch(url)['response']['docs']:
            key=item['identifier']
            if not re.fullmatch(r'[A-Za-z0-9_.-]{1,120}',key) or key in ('.','..'):continue
            if not re.match(r'^https?://creativecommons\.org/(licenses/by(-sa)?/|publicdomain/)',str(item.get('licenseurl',''))):continue
            yield key,str(item['title'])+' · check language',IA+'/details/'+key
    elif provider=='subsource':
        params=dict(searchType='imdb',imdb=q) if re.fullmatch(r'tt[0-9]{5,12}',q) else dict(searchType='text',q=q)
        movies=fetch(SS+'movies/search?'+urlencode(params),api='subsource')['data']
        LANGUAGES=json.loads(Path(__file__).with_name('speech-packs.json').read_bytes())['names']
        if lang not in LANGUAGES:raise Refusal('unsupported_language')
        language=LANGUAGES[lang].casefold()
        for movie in movies[:3]:
            mid=int(movie['movieId'])
            if mid<=0:continue
            query=urlencode(dict(movieId=mid,language=language,page=1,limit=10,sort='popular'))
            items=fetch(SS+'subtitles?'+query,api='subsource')['data']
            for row in items[:8]:
                if str(row.get('language',language)).casefold()!=language:continue
                sid=int(row['subtitleId'])
                if sid<=0:continue
                release=str(row.get('releaseInfo') or row.get('releaseName') or sid)
                yield str(sid),str(movie['title'])+' '+str(movie.get('releaseYear') or '')+' · '+release,'https://subsource.net/'
    elif provider=='opensubtitles':
        url=OS+'subtitles?'+urlencode(dict(query=q,languages=lang))
        for r in fetch(url,api=True)['data']:
            a=r['attributes']
            if a.get('language')!=lang:continue
            for f in a['files']:
                if int(f['file_id'])<=0:continue
                page=a.get('url','')
                yield str(int(f['file_id'])),str(f['file_name']),page if allowed(page,'opensubtitles.com') else 'https://www.opensubtitles.com/'
    else:raise Refusal('unknown_provider')
def caption(provider,key,lang):
    remaining=None
    if provider=='commons':
        params=dict(action='query',pageids=key,prop='revisions',rvprop='content',rvslots='main',format='json',formatversion=2)
        p=fetch(WM+'?'+urlencode(params))['query']['pages'][0]
        if p['ns']!=102 or not p['title'].lower().endswith('.'+lang+'.srt'):raise Refusal('wrong_language')
        text=p['revisions'][0]['slots']['main']['content']
    elif provider=='archive':
        entry=fetch(IA+'/metadata/'+key)
        if entry.get('is_dark') or entry['metadata'].get('access-restricted-item'):raise Refusal('restricted')
        matches=[f['name'] for f in entry['files'] if not f.get('private') and re.fullmatch(r'[^/\\]{1,220}\.srt',f['name'],re.I) and int(f.get('size',0))<=800000]
        selected=[f for f in matches if re.search(r'[._-]'+lang+r'\.srt$',f,re.I)]
        if len(selected)!=1:
            tag=entry['metadata'].get('language')
            if len(matches)!=1 or str(tag).lower() not in (lang,{'te':'tel','en':'eng'}.get(lang),{'te':'telugu','en':'english'}.get(lang)):raise Refusal('language_or_edition_unclear')
            selected=matches
        text=fetch(IA+'/download/'+key+'/'+quote(selected[0],safe=''),raw=True)
    elif provider=='subsource':
        text=fetch(SS+'subtitles/'+str(int(key))+'/download',api='subsource',archive=True)
    else:
        link=fetch(OS+'download',dict(file_id=int(key),sub_format='srt'),api=True)
        if not allowed(link['link'],'opensubtitles.com'):raise Refusal('unexpected_download_host')
        remaining=link.get('remaining')
        text=fetch(link['link'],raw=True)
    if '-->' not in text or '\0' in text or len(text.encode())>800000:raise Refusal('invalid_or_large_track')
    return dict(track=text,remaining=remaining)
def handle(msg):
    if set(msg)-{'operation','source','title','language','id','rights'} or msg.get('rights') is not True:raise Refusal('confirmation_needed')
    source=msg['source'];lang=msg['language'];op=msg['operation']
    if not isinstance(lang,str) or not re.fullmatch(r'[a-z]{2,3}(?:-[A-Za-z0-9]{2,4})?',lang) or op not in ('search','read'):raise Refusal('unsupported')
    # Recompute the shortlist. Never accept a path, URL or unrelated file ID.
    choices=[]
    for key,label,page in options(source,title(msg['title']),lang):
        choices.append(dict(id=key,label=label[:180],page=page))
        if len(choices)==8:break
    if op=='search':return dict(choices=choices)
    if not any(msg['id']==x['id'] for x in choices):raise Refusal('selection_changed')
    return caption(source,msg['id'],lang)
def answer(data):
    try:return handle(json.loads(data))
    except Refusal as ex:return dict(error=str(ex))
    except Exception:return dict(error='source_unavailable')
def framed(reader,writer):
    header=reader.read(4)
    if len(header)!=4:return
    size=struct.unpack('<I',header)[0]
    if not 0<size<=4096:return
    data=reader.read(size)
    if len(data)!=size:return
    result=json.dumps(answer(data),ensure_ascii=False).encode()
    if len(result)>1000000:result=b'{"error":"response_too_large"}'
    writer.write(struct.pack('<I',len(result))+result);writer.flush()
if __name__=='__main__':
    if len(sys.argv)>1 and re.fullmatch(r'chrome-extension://[a-p]{32}/',sys.argv[1]):
        # Chrome/Edge verify allowed_origins in the locally registered manifest.
        if sys.platform=='win32':
            import msvcrt
            for stream in (sys.stdin,sys.stdout):msvcrt.setmode(stream.fileno(),os.O_BINARY)
        framed(sys.stdin.buffer,sys.stdout.buffer)
    else:
        p=argparse.ArgumentParser(description='Find permitted captions. Sends your query to the selected public API.')
        p.add_argument('source',choices=['commons','archive','opensubtitles','subsource'])
        p.add_argument('title')
        p.add_argument('--language',default='en')
        p.add_argument('--id');p.add_argument('--output',type=Path)
        args=p.parse_args()
        if bool(args.id)!=bool(args.output):p.error('Pair --id and a new --output path')
        r=answer(json.dumps(dict(source=args.source,title=args.title,language=args.language,operation='read' if args.id else 'search',id=args.id,rights=True)))
        if 'track' in r:
            from draft import commit
            if not args.output.name.endswith('.srt'):p.error('Choose an .srt file')
            commit(args.output,r.pop('track'));r['saved']=True
        print(json.dumps(r))
        if 'error' in r:sys.exit(1)
