"""T10. Production manifest and one public, signed-out service page. Do not inspect site data."""
from playwright.sync_api import sync_playwright,expect
from pathlib import Path
from urllib.parse import urlsplit
import tempfile,hashlib,zipfile,json,os
with sync_playwright() as p,tempfile.TemporaryDirectory() as td:
    folder=Path(td)/'addon'
    with zipfile.ZipFile('build/NoSpoil-companion-0.8.1.zip') as z:z.extractall(folder)
    manifest=json.loads((folder/'manifest.json').read_bytes())
    assert 'host_permissions' not in manifest and 'content_scripts' not in manifest
    exe=Path(os.environ['LOCALAPPDATA'])/'ms-playwright/chromium-1248/chrome-win64/chrome.exe'
    ctx=p.chromium.launch_persistent_context(Path(td)/'profile',executable_path=exe,headless=True,
        args=[f'--disable-extensions-except={folder}',f'--load-extension={folder}','--disable-background-networking','--mute-audio'])
    try:
        site=ctx.pages[0]
        response=site.goto('https://www.youtube.com/t/terms',wait_until='commit',timeout=30000)
        assert response.ok and urlsplit(site.url).hostname=='www.youtube.com',response.status
        client=ctx.new_page()
        attempted=[]
        def block(r):
            attempted.append(1)
            r.abort()
        client.route('https://**/*',block)
        eid=hashlib.sha256(str(folder).encode('utf-16le')).hexdigest()[:32]
        url='chrome-extension://'+''.join(chr(97+int(c,16)) for c in eid)+'/companion.html'
        client.goto(url)
        tid=client.evaluate("async()=> (await chrome.tabs.query({})).find(t=>!t.active).id")
        client.goto(url+'?tab='+str(tid))
        # Instrument the extension only. Fail closed if it attempts site code or the native helper.
        client.evaluate("""()=>{
         window.calls=0;
         for(const [o,k] of [[chrome.scripting,'executeScript'],[chrome.runtime,'sendNativeMessage']]){
           const deny=()=>{window.calls++;throw Error('denied')};
           o[k]=deny;if(o[k]!==deny)throw Error('instrumentation unavailable')
         }
        }""")
        client.check('#auto');client.check('#authorized');client.click('#connect')
        expect(client.locator('#notice')).to_contain_text('manual title')
        expect(client.locator('#query')).to_have_value('')
        assert not client.is_checked('#auto') and not client.evaluate('calls') and not attempted
        assert urlsplit(site.url).hostname=='www.youtube.com'
        print('PASS',ctx.browser.version,'signed-out public YouTube terms page',response.status,'production manifest, no host grant, no injection or provider attempt, manual clock offered')
    finally:ctx.close()
