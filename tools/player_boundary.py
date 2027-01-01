"""Exercise T06/P02 with actual media and native cues in isolated desktop profiles."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
import tempfile
with sync_playwright() as p,tempfile.TemporaryDirectory() as tmp:
    second=Path(tmp)/'next.srt'
    second.write_bytes(b'1\n00:00:12,000 --> 00:00:17,200\nNext episode.\n')
    for channel in ('chrome','msedge'):
        browser=p.chromium.launch(channel=channel,headless=True,args=['--mute-audio'])
        page=browser.new_page(offline=True)
        page.set_default_timeout(6000)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(Path('build/desktop/index.html').absolute().as_uri())
        page.set_input_files('#media','research/lab/demo.mp4')
        expect(page.locator('#status')).to_have_text('Ready')
        page.set_input_files('#track','fixtures/witness.srt')
        expect(page.locator('#trackState')).to_contain_text('1 cues')
        page.click('#edit');page.click('button[value=ok]')
        page.fill('#mark','15.100');page.click('#approve')
        page.click('#view');page.check('input[value=approved]')
        expect(page.locator('#status')).to_have_text('Approved edits')
        page.evaluate("window.v=document.querySelector('video');window.box=document.querySelector('#captions')")
        def wait_frame(condition):
            assert page.evaluate("""()=>new Promise(resolve=>{
                const deadline=performance.now()+5000;
                function frame(){
                    if("""+condition+""")resolve(true);
                    else if(performance.now()>deadline)resolve(false);
                    else requestAnimationFrame(frame)
                }
                frame()
            })"""),condition
        def seek(t,text):
            page.evaluate("t=>{v.pause();v.currentTime=t}",t)
            wait_frame(f"!v.seeking && v.paused && Math.abs(v.currentTime-{t})<.001")
            expect(page.locator('#captions')).to_have_text(text)
            assert page.locator('#captions span').count()==int(bool(text))
        for speed in [1.0,1.25,0.75]:
            page.evaluate("r=>v.playbackRate=r",speed)
            seek(15.099,'The only witness was')
            seek(15.100,'my sister.')
            seek(17.2,'')
            seek(12.5,'The only witness was')
        page.evaluate("""()=>{
           const t=window.t=v.addTextTrack('subtitles','Source','en');
           t.addCue(new VTTCue(12,17.2,'Native source'));t.mode='showing'
        }""")
        wait_frame("t.activeCues.length===1 && !box.textContent")
        assert page.evaluate("t.mode==='showing'")
        page.evaluate("t.mode='disabled'")
        expect(page.locator('#captions')).to_have_text('The only witness was')
        page.evaluate("v.play()")
        page.set_input_files('#media','research/lab/demo.mp4')
        expect(page.locator('#status')).to_have_text('Ready')
        expect(page.locator('#captions')).to_have_text('')
        page.evaluate("""()=>{
         window.stale=[];new MutationObserver(()=>{if(box.textContent && box.textContent!=='Next episode.')stale.push(1)})
              .observe(box,{childList:true,subtree:true,characterData:true})
        }""")
        page.set_input_files('#track',str(second))
        expect(page.locator('#trackState')).to_contain_text('1 cues')
        seek(15.1,'Next episode.')
        page.evaluate("v.play()")
        wait_frame("v.currentTime>15.4")
        assert page.evaluate("!stale.length && box.textContent==='Next episode.' && v.controls")
        assert not errors,errors
        print('PASS',channel,browser.version,'half-open 15.099/15.100, pause, backward, 3 speeds, native exclusivity, source switch, no stale paint')
        browser.close()
