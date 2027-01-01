"""Real decoder and WebVTT cue on an owned offline test document."""
from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import base64
module='data:text/javascript;base64,'+base64.b64encode(Path('adapters/sdk.mjs').read_bytes()).decode()
with sync_playwright() as p:
 for channel in ('chrome','msedge'):
    browser=p.chromium.launch(channel=channel,headless=True,args=['--mute-audio'])
    page=browser.new_page(offline=True)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content('<input type="file"><video muted controls></video><output></output>')
    page.set_input_files('input','research/lab/demo.mp4')
    page.evaluate("""async url=>{
        const {companion}=await import(url);
        window.v=document.querySelector('video');
        window.out=document.querySelector('output');
        v.src=URL.createObjectURL(document.querySelector('input').files[0]);
        await new Promise(r=>v.onloadedmetadata=r)
        window.spans=[{start:12000000,end:15100000,text:'The only witness was '},{start:15100000,end:17200000,text:'my sister.'}]
        window.attach=()=>{window.stopSdk=companion(v,out,'synthetic-v1',spans)}
        v.currentTime=14.6;await new Promise(r=>v.onseeked=r)
        attach();window.old=stopSdk;attach();old()
    }""",module)
    box=page.locator('output')
    expect(box).to_have_text('The only witness was')
    page.evaluate("v.play()")
    expect(box).to_have_text('my sister.')
    page.evaluate("v.pause();v.currentTime=13")
    expect(box).to_have_text('The only witness was')
    page.evaluate("v.playbackRate=1.25")
    expect(box).to_have_text('')
    page.evaluate("""()=>{
        attach()
        const track=window.nativeTrack=v.addTextTrack('subtitles','Source','en')
        track.addCue(new VTTCue(12,17.2,'Original'))
        track.mode='showing'
    }""")
    expect(box).to_have_text('')
    assert page.evaluate("nativeTrack.mode==='showing' && nativeTrack.activeCues.length===1")
    assert page.evaluate("()=>{try{attach();return false}catch(e){return e.message==='unsupported_feature'}}")
    page.evaluate("nativeTrack.mode='disabled';attach();v.removeAttribute('src');v.load()")
    expect(box).to_have_text('')
    page.evaluate('stopSdk();stopSdk()')
    assert not errors,errors
    print('PASS',channel,browser.version,'real play, backward seek, duplicate attach, rate invalidation, visible native cue, source removal, detach')
    page.close();browser.close()
