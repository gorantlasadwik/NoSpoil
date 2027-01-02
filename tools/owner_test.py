"""Check extracted local player, owner controls, rights and media state in Chromium and Edge."""
from pathlib import Path
import hashlib, os, tempfile, zipfile
from playwright.sync_api import sync_playwright, expect

archive=Path('build/NoSpoil-player-local.zip')
proof=Path('build/local-checks')
raw="""1
00:00:00,000 --> 00:00:02,000
Welcome home.

2
00:00:02,000 --> 00:00:04,000
మనం ఇంటికి వెళ్దాం.

3
00:00:04,000 --> 00:00:07,000
Time to go.
"""
def run(pw,name,exe):
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(archive) as z:z.extractall(tmp)
        browser=pw.chromium.launch(executable_path=exe,headless=True,args=['--mute-audio'])
        try:
            print(name,browser.version,hashlib.sha256(archive.read_bytes()).hexdigest(),flush=True)
            page=browser.new_page(viewport=dict(width=1100,height=920))
            page.set_default_timeout(7000)
            errors=[];net=[]
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.on('console',lambda e:print('Console error',e.text.split(':')[0][:20]) if e.type=='error' else None)
            page.on('request',lambda r:net.append(1) if r.url.startswith("http") else None)
            page.context.set_offline(True)
            page.goto((Path(tmp)/'player.html').as_uri())
            L=page.locator
            button=page.get_by_role("button",name="NoSpoil subtitles")
            captions=L('.nosp-captions')
            expect(button).to_have_count(0)
            assert page.evaluate("""()=>['netflix','jiohotstar','primevideo','aha','zee5','youtube','jiocinema','sonyliv','airtelxstream','xstreamplay','hoichoi','sunnxt','mxplayer'].every(host=>{
                try{NoSpoil.mountSettings({host})}catch(e){return e.message==='permission_denied'}
                return false
            })""")
            page.set_input_files('#media','research/lab/demo.mp4')
            expect(L('#file')).to_be_enabled()
            def upload(text):
                page.set_input_files('#file',dict(name='test.srt',mimeType='text/plain',buffer=text.encode()))
            upload(raw.replace("00:00:07","23:00:07"))
            expect(L('#status')).to_contain_text("Check the file")
            expect(L('#approve')).to_be_disabled()
            upload(raw)
            expect(L('#status')).to_contain_text('Local check complete')
            expect(button).to_have_count(0)
            assert 'Welcome home.' not in L('body').inner_text()
            L('#approve').check()
            expect(button).to_have_count(1)
            assert L('#gear').evaluate("b=>b.previousElementSibling.classList.contains('nosp-toggle')")
            assert button.bounding_box()['x']+button.bounding_box()['width']<=L('#gear').bounding_box()['x']
            button.evaluate('b=>b.click()')
            expect(captions).to_be_empty()
            button.click()
            expect(captions).to_have_text('Welcome home.')
            assert L('#media').evaluate('e=>e.files.length===1') and '/' in L('#time').inner_text()
            page.mouse.move(10,10)
            page.screenshot(path=proof/(name+'-native-player.png'))
            page.evaluate(Path("research/lab/a11y/node_modules/axe-core/axe.min.js").read_text("utf8"))
            for width in [320,768,1366]:
                page.set_viewport_size({"width":width,"height":920})
                checks=page.evaluate("""async()=>{
                 const gear=document.querySelector("#gear").getBoundingClientRect();
                 const icon=document.querySelector(".nosp-toggle").getBoundingClientRect();
                 const report=await axe.run(document,{preload:false});
                 return {visible:icon.left>=0&&icon.right<=gear.left&&gear.right<=innerWidth,
                    fits:document.documentElement.scrollWidth<=innerWidth,
                    violations:report.violations.map(v=>[v.id,v.nodes.map(n=>n.target)])}
                }""")
                print('axe',width,checks,flush=True)
                assert checks['visible'] and checks['fits'] and not checks['violations']
            L('#gear').click()
            expect(L('#preferences')).to_be_visible()
            L('#size').select_option('40')
            assert captions.evaluate('c=>getComputedStyle(c).fontSize')=='40px'
            L('#gear').click()
            L('#play').click()
            expect(captions).to_have_text('మనం ఇంటికి వెళ్దాం.')
            L('#play').click()
            assert L('#video').evaluate('v=>v.paused')
            L('#video').evaluate('v=>v.currentTime=5')
            expect(captions).to_have_text('Time to go.')
            L('#video').evaluate('v=>v.currentTime=1')
            expect(captions).to_have_text('Welcome home.')
            L('#full').click()
            page.wait_for_function('document.fullscreenElement===document.getElementById("player")')
            expect(button).to_be_visible()
            expect(captions).to_have_text('Welcome home.')
            button.press('Escape')
            expect(captions).to_be_empty()
            button.press('Enter')
            expect(captions).to_have_text('Welcome home.')
            if page.evaluate('!!document.fullscreenElement'):L('#full').click()
            print('PASS adjacent Settings, user gesture, real playback, Telugu, seeking, fullscreen, keyboard',flush=True)
            L('#video').evaluate('v=>{window.nativeTrack=v.addTextTrack("subtitles","Original","en");nativeTrack.mode="showing"}')
            expect(button).to_be_disabled()
            expect(captions).to_be_empty()
            assert page.evaluate('nativeTrack.mode')=='showing'
            page.evaluate('nativeTrack.mode="disabled"')
            expect(button).to_be_enabled()
            expect(captions).to_be_empty()
            button.press('Space')
            expect(captions).to_have_text('Welcome home.')
            L('#approve').uncheck()
            expect(button).to_have_count(0)
            expect(captions).to_have_count(0)
            assert page.evaluate("""()=>{
              window.id="episode1";window.allowed=true;
              const mount=()=>NoSpoil.mountSettings({host:"owned-html",player:document.querySelector("#player"),
                video:document.querySelector("video"),settings:document.querySelector("#gear"),
                track:{reviewed:true,rate:1,mediaId:"episode1",spans:[{text:"Present.",start:0,end:7000000}]},
                mediaId:()=>window.id,allowed:()=>window.allowed});
              window.mount=mount;const old=mount();window.ui=mount();old.destroy();return true
            }""")
            expect(button).to_have_count(1)
            button.click()
            expect(captions).to_have_text('Present.')
            page.evaluate('window.id="episode2";ui.refresh()')
            expect(button).to_have_count(0)
            page.evaluate('window.id="episode1";window.ui=mount();window.allowed=false;ui.refresh()')
            expect(button).to_have_count(0)
            page.evaluate('window.allowed=true;window.ui=mount();document.querySelector("video").playbackRate=1.25')
            expect(button).to_have_count(0)
            page.evaluate('document.querySelector("video").playbackRate=1')
            page.wait_for_timeout(150)
            page.evaluate('window.ui=mount();document.querySelector("#gear").remove()')
            expect(button).to_have_count(0)
            L('#clear').click()
            expect(L('#file')).to_be_disabled()
            assert L('#media').evaluate('e=>!e.files.length') and L('#file').evaluate('e=>!e.files.length')
            assert not errors and not net,(errors,len(net))
            print("PASS grant withdrawal, episode and speed change, native priority, remount, teardown, zero network",flush=True)
        finally:browser.close()
with sync_playwright() as pw:
    run(pw,'chromium',Path(os.environ['LOCALAPPDATA'])/'ms-playwright/chromium-1248/chrome-win64/chrome.exe')
    run(pw,'edge',Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'))
