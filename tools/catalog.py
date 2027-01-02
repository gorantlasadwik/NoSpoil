"""Optional desktop catalog launcher. Only serves bundled UI and typed searches."""
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlencode, urlsplit
import argparse
import json
import re
import secrets
import sys
import threading
import webbrowser

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import subtitle_sources as sources

ASSETS = {name: mime for mime, names in [
    ('text/html', ['index.html', 'companion.html']),
    ('text/css', ['style.css', 'companion.css']),
    ('text/javascript', ['app.js', 'languages.js', 'local.js', 'companion.js', 'platforms.js','align.js', 'worker-source.js']),
    ('image/svg+xml', ['landscape.svg'])
] for name in names}
BLENDER = {
    'sintel': ('https://durian.blender.org/wp-content/content/subtitles/sintel_', 'en es fr de nl it pt pl ru'),
    'steel': ('https://download.blender.org/demo/movies/ToS/subtitles/TOS-', 'en de es fr-orig it nl no ru CH CH-traditional CZ Croatian Dansk GK HE HU Indonesian JP PL-please-review PT-PT PT-BR Persian')
}

def subtitle(msg, keyed):
    if (not isinstance(msg,dict) or msg.get('rights') is not True or
            set(msg) != {'operation','source','title','language','id','rights'}):
        raise sources.Refusal('confirmation_needed')
    query = sources.title(msg['title'])
    source,lang,op = msg['source'],msg['language'],msg['operation']
    if not re.fullmatch(r'[a-z]{2,3}(?:-[A-Za-z0-9]{2,4})?',lang):
        raise sources.Refusal('unsupported_language')
    if op not in ('search','read') or (op=='read') != bool(msg['id']):
        raise sources.Refusal('invalid_operation')
    if source in ('opensubtitles','subsource'):
        if not keyed:
            raise sources.Refusal('keyed_access_disabled')
        return sources.handle(msg)
    if source=='archive':
        result=sources.handle(msg)
        for item in result.get('choices',[]):
            item['title']=item['label'].removesuffix(' · check language')
        return result
    if source=='blender' and op=='read':
        for base,codes in BLENDER.values():
            for code in codes.split():
                url=base+code+'.srt'
                if msg['id']==url:
                    return dict(track=sources.fetch(url,raw=True))
    if source=='nasa' and lang=='en':
        data=sources.fetch('https://images-api.nasa.gov/search?'+urlencode(
            dict(title=query,media_type='video',page_size=12)))
        choices=[]
        for item in data['collection']['items']:
            meta=item['data'][0]
            key=meta.get('nasa_id','')
            if not re.fullmatch(r'[A-Za-z0-9_.-]{1,140}',key) or key in ('.','..'):
                continue
            for link in item.get('links',[]):
                url=link.get('href','')
                parts=urlsplit(url)
                if (link.get('rel')!='captions' or parts.netloc!='images-assets.nasa.gov'
                        or parts.scheme!='https' or not parts.path.startswith('/video/')
                        or not parts.path.lower().endswith(('.srt','.vtt'))):
                    continue
                if op=='read' and msg['id']==key:
                    text=sources.fetch(url,raw=True)
                    if len(text.encode())<90:
                        raise sources.Refusal('incomplete_track')
                    return dict(track=text)
                choices.append(dict(id=key,title=meta['title'],label=meta['title'][:160],
                                    page='https://images.nasa.gov/details/'+key))
                break
        if op=='search':
            return dict(choices=choices)
    raise sources.Refusal('selection_changed')

class Catalog(ThreadingHTTPServer):
    def __init__(self, keyed=False):
        self.keyed=keyed
        self.prefix='/'+secrets.token_urlsafe(32)+'/'
        self.slots=threading.BoundedSemaphore(5)
        super().__init__(('127.0.0.1',0),Page)
        self.host='127.0.0.1:'+str(self.server_port)
        self.url='http://'+self.host+self.prefix+'index.html'

    def handle_error(self,request,client_address):
        # Never print request data or title-bearing tracebacks.
        pass

class Page(BaseHTTPRequestHandler):
    timeout=15

    def log_message(self,*args):
        pass

    def send(self,code=404,data=b'',mime='text/plain'):
        self.send_response(code)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"frame-ancestors 'self'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.headers.get('Host')!=self.server.host or not self.path.startswith(self.server.prefix):
            return self.send()
        name=self.path[len(self.server.prefix):]
        if name=='companion.html?finder':
            name='companion.html'
        path=ROOT/name
        if name not in ASSETS or path.is_symlink() or not path.is_file():
            return self.send()
        data=path.read_bytes()
        if name=='companion.html':
            flag=b'keyed' if self.server.keyed else b'public'
            data=data.replace(b'<html lang="en">',b'<html lang="en" data-catalog="'+flag+b'">',1)
        self.send(200,data,ASSETS[name])

    def do_POST(self):
        if (self.path!=self.server.prefix+'catalog' or self.headers.get('Host')!=self.server.host or
                self.headers.get('Origin')!='http://'+self.server.host or
                self.headers.get('Content-Type')!='application/json' or self.headers.get('Transfer-Encoding')):
            return self.send(403)
        length=self.headers.get('Content-Length','')
        if not re.fullmatch('[0-9]{1,4}',length) or not 1<=int(length)<=4096:
            return self.send(413)
        if not self.server.slots.acquire(blocking=False):
            return self.send(429)
        try:
            try:
                result=subtitle(json.loads(self.rfile.read(int(length))),self.server.keyed)
            except sources.Refusal as exc:
                result=dict(error=str(exc))
            except Exception:
                result=dict(error='source_unavailable')
            data=json.dumps(result,ensure_ascii=False).encode()
            if len(data)>2200000:
                return self.send(413)
            self.send(200,data,'application/json')
        finally:
            self.server.slots.release()

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--keyed',action='store_true',help='Allow manual key-based requests using environment credentials. Provider quotas apply.')
    args=parser.parse_args()
    with Catalog(args.keyed) as server:
        print('Local editor running. Press Ctrl+C here to stop. Keep this private link on this device.')
        if not webbrowser.open(server.url):
            print(server.url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
