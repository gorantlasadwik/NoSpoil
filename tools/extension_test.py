from playwright.sync_api import sync_playwright,expect
import os,tempfile,hashlib,json,sys
from pathlib import Path
folder=Path('build/extension').absolute()
manifest=json.loads((folder/'manifest.json').read_text())
assert not any(manifest.get(k) for k in ['content_scripts','permissions','host_permissions','optional_permissions','background'])
browser=Path(os.environ['LOCALAPPDATA'])/'ms-playwright/chromium-1248/chrome-win64/chrome.exe'
if len(sys.argv)>1:
    browser=Path({'chrome':r'C:\Program Files\Google\Chrome\Application\chrome.exe','msedge':r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'}[sys.argv[1]])
key=hashlib.sha256(str(folder).encode('utf-16le')).hexdigest()[:32]
eid=''.join(chr(97+int(c,16)) for c in key)
with sync_playwright() as p,tempfile.TemporaryDirectory() as profile:
    ctx=p.chromium.launch_persistent_context(profile,executable_path=str(browser),headless=True,args=[f'--disable-extensions-except={folder}',f'--load-extension={folder}','--disable-background-networking'])
    try:
        page=ctx.pages[0]
        page.on('pageerror',lambda e:print(str(e)[:100]))
        print('Chromium',ctx.browser.version)
        page.goto('chrome-extension://'+eid+'/index.html')
        page.set_input_files('#track','fixtures/witness.srt')
        expect(page.locator('#trackState')).to_contain_text('1 cues')
        assert 'my sister' not in page.locator('body').text_content()
        print('PASS installed extension local Wasm, zero site grants')
    finally:ctx.close()
