"""Exercise the extracted launcher, its typed requests and public sources. No provider keys."""
from pathlib import Path
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright,expect
from threading import Thread
from urllib.request import urlopen,Request
from urllib.error import HTTPError
import sys,os,zipfile,json,hashlib

def verify(p,exe,helper):
    with helper.Catalog() as server:
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        browser=p.chromium.launch(executable_path=exe,headless=True)
        page=browser.new_page()
        requests=[];errors=[]
        page.on('request',lambda r:requests.append(r.url) if not r.url.startswith(('http://'+server.host+'/','blob:http://'+server.host+'/')) else None)
        page.on('pageerror',lambda e:errors.append(str(e)))
        if '--debug' in sys.argv:
            page.on('console',lambda r:print(r.text[:160]))
            page.on('response',lambda r:print(r.status,r.url.split('/')[-1][:30]) if r.status>=400 else None)
        try:
            assert server.server_address[0]=='127.0.0.1'
            for path in ['catalog.py','subtitle_sources.py','../','settings.json','sample.srt']:
                try:urlopen(server.url.removesuffix('index.html')+path,timeout=3)
                except HTTPError as e:assert e.code==404
                else:raise AssertionError('unexpected static response')
            for origin,expected in [('https://unrelated.invalid',403),('http://'+server.host,200)]:
                msg=dict(source='opensubtitles',title='Example',language='en',rights=True,operation='search',id=None)
                req=Request(server.url.removesuffix('index.html')+'catalog',data=json.dumps(msg).encode(),
                            headers={'Content-Type':'application/json','Origin':origin})
                try:
                    with urlopen(req,timeout=3) as res:
                        assert res.status==expected and json.load(res)==dict(error='keyed_access_disabled')
                except HTTPError as e:assert e.code==expected
            page.goto(server.url)
            page.click('#findOnline')
            f=page.frame_locator('#catalogFrame iframe')
            expect(f.locator('#lookupHelp')).to_contain_text('helper active')
            assert not requests and not errors,([u.split(":")[0] for u in requests], errors)
            f.locator('#rights').check()
            if '--live' in sys.argv:
                for source,title in [('blender','Sintel'),('blender','Tears of Steel'),('nasa','We Are Going'),
                                     ('archive','Inane Debates'),('commons','Big Buck Bunny'),('tsdb','Sintel')]:
                    f.locator('#source').select_option(source)
                    f.locator('#query').fill(title)
                    if source in ('archive','commons'):
                        f.locator('#search').click()
                        f.locator('#results button').first.click(timeout=37000)
                    else:f.locator('#find').click()
                    expect(f.locator('#search')).to_be_enabled(timeout=65000)
                    print(browser.version,source,title,f.locator('#log').inner_text()[:32],
                          f.locator('#info').inner_text()[:30],flush=True)
                    expect(f.locator('#sendTrack')).to_be_enabled()
                    with page.expect_download() as download:f.locator('#save').click()
                    assert b'-->' in download.value.path().read_bytes()
                f.locator('#sendTrack').click()
                expect(page.locator('#trackState')).to_contain_text('cues')
                assert requests and all(u.startswith(('https://commons.wikimedia.org/',
                    'https://api.thesubtitledb.org/','https://files.thesubtitledb.org/')) for u in requests)
            else:
                assert f.locator('#source option[value="opensubtitles"]').count()==0
            assert not errors,errors
            print('PASS',browser.version,'local launcher, static allowlist, origin and keyed gates, explicit consent',flush=True)
        finally:
            browser.close()
            server.shutdown()
            thread.join(5)
with TemporaryDirectory() as folder:
    package=Path('build/NoSpoil-desktop-0.8.1.zip')
    with zipfile.ZipFile(package) as archive:archive.extractall(folder)
    sys.path.insert(0,folder)
    sys.dont_write_bytecode=True
    import catalog
    assert catalog.ROOT==Path(folder).resolve()
    with sync_playwright() as pw:
        for exe in [Path(os.environ['LOCALAPPDATA'])/'ms-playwright/chromium-1248/chrome-win64/chrome.exe',
                    Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')]:
            verify(pw,exe,catalog)
    assert sorted(p.name for p in Path(folder).iterdir())==sorted(archive.namelist())
    print('PASS no extra files',hashlib.sha256(package.read_bytes()).hexdigest())
