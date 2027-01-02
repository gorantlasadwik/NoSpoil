"""Test the product deny list in an isolated browser. No real service traffic or accounts."""
import tempfile,zipfile,os,sys,json,hashlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
sites=['www.youtube.com','www.netflix.com','www.primevideo.com','www.hotstar.com','www.jiohotstar.com','www.amazon.in']
if '--local' in sys.argv:
    from platform_cases import CASES
    sites=[case[0] for case in CASES]
with sync_playwright() as pw:
 for exe in [Path(os.environ['LOCALAPPDATA'])/'ms-playwright/chromium-1248/chrome-win64/chrome.exe',Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')]:
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)
        addon=root/'addon'
        with zipfile.ZipFile('build/NoSpoil-companion-local.zip' if '--local' in sys.argv else 'build/NoSpoil-companion-0.8.1.zip') as z:z.extractall(addon)
        path=addon/'manifest.json'
        config=json.loads(path.read_bytes())
        assert 'host_permissions' not in config
        config['host_permissions']=['https://'+host+'/*' for host in sites]
        path.write_text(json.dumps(config))
        ctx=pw.chromium.launch_persistent_context(root/'profile',headless=True,executable_path=exe,
           args=[f'--disable-extensions-except={addon}',f'--load-extension={addon}','--disable-background-networking','--mute-audio'])
        try:
            page=ctx.pages[0]
            page.route('https://**/*',lambda r:r.fulfill(content_type='text/html',
              body='<title>Private episode canary</title><input type=file><video muted controls></video>'))
            client=ctx.new_page()
            client.set_default_timeout(4500)
            external=[]
            def block(route):
                external.append(route.request.url)
                route.abort()
            client.route('https://**/*',block)
            identifier=hashlib.sha256(str(addon).encode('utf-16le')).hexdigest()[:32]
            base='chrome-extension://'+''.join(chr(97+int(c,16)) for c in identifier)+'/companion.html'
            client.goto(base)
            tab=client.evaluate('async()=> (await chrome.tabs.query({})).find(t=>!t.active).id')
            for host in sites:
                page.goto('https://'+host+'/watch')
                page.set_input_files('input','research/lab/demo.mp4')
                page.evaluate("""async()=>{window.v=document.querySelector('video');
                  v.src=URL.createObjectURL(document.querySelector('input').files[0]);
                  await new Promise(r=>v.onloadedmetadata=r);
                  v.currentTime=13;await new Promise(r=>v.onseeked=r);
                  window.t=v.addTextTrack('subtitles','Private','en');
                  t.addCue(new VTTCue(10,15,'Private caption canary'));t.mode='showing'}""")
                client.goto(base+'?tab='+str(tab))
                assert client.evaluate('async id=>new URL((await chrome.tabs.get(id)).url).hostname',tab)==host
                client.check('#auto');client.check('#authorized');client.click('#connect')
                expect(client.locator('#notice')).to_contain_text('manual title')
                expect(client.locator('#query')).to_have_value('')
                expect(client.locator('#save')).to_be_disabled()
                assert not client.is_checked('#auto') and not external
                assert page.evaluate("v.currentTime===13&&v.controls&&v.paused&&t.mode==='showing'")
                print('PASS',ctx.browser.version,host,'intercepted origin, blocked attach, query withheld, original unchanged',flush=True)
        finally:ctx.close()
