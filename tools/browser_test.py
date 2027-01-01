from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import tempfile,time,sys,traceback,json,os
def run(p,channel):
    b=p.chromium.launch(channel=channel,headless=True,args=['--mute-audio','--disable-background-networking'])
    page=b.new_page(viewport={'width':1280,'height':880},offline=True)
    messages=[];errors=[];outside=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.on("console",lambda m:messages.append(m.text[:200]) if m.type=='error' else None)
    page.on('request',lambda r:outside.append(r.url.split(':')[0]) if r.url.startswith('http') else None)
    page.set_default_timeout(6000)
    f=Path(os.environ.get('NOSPOIL_TEST_PAGE','build/desktop/index.html')).absolute().as_uri()
    try:
        page.goto(f)
        page.screenshot(path=f'evidence/{channel}-081.png')
        page.set_input_files('#media','research/lab/demo.mp4')
        expect(page.locator("#status")).to_have_text("Ready")
        page.set_input_files('#track','research/lab/demo.srt')
        expect(page.locator('#trackState')).to_contain_text('4 cues')
        assert 'my sister' not in page.locator('body').text_content()
        page.click('#edit');page.click('button[value=ok]')
        page.select_option('#list','2');page.select_option('#word','4')
        page.fill('#mark','16.800');expect(page.locator('#approve')).to_be_disabled()
        expect(page.locator('#reason')).to_contain_text('minimum_duration')
        page.fill('#mark','15.100');page.click('#approve')
        page.click('#lock');expect(page.locator('#approve')).to_be_disabled()
        page.click('#undo');page.click('#undo');page.click('#redo')
        with page.expect_download() as d:page.click('#save')
        with tempfile.TemporaryDirectory() as td:
            proj=Path(td)/'test.json';d.value.save_as(proj)
            page.click('#reject');page.set_input_files('#project',proj)
            expect(page.locator('#mark')).to_have_value('15.100')
            with page.expect_download() as sub:page.click('#export')
            out=Path(td)/'saved.srt';sub.value.save_as(out)
            raw=out.read_bytes()
            assert b'00:00:15,100' in raw and raw.count(b'my sister.')==1 and b'[OFFSCREEN]' in raw
            Path('research/lab/demo.nospoil.en.srt').write_bytes(raw)
        page.click('#compare')
        expect(page.locator('#status')).to_have_text('A · Original')
        page.evaluate("document.querySelector('video').currentTime=13.0")
        expect(page.locator('#captions')).to_contain_text('my sister')
        page.click('#compare')
        expect(page.locator('#status')).to_have_text('B · Proposal')
        page.evaluate("document.querySelector('video').currentTime=13.0")
        expect(page.locator('#captions')).to_have_text('The only witness was')
        page.evaluate("document.querySelector('video').pause()")
        # The source intentionally contains the complete current cue at 13 s.
        # Verify the approved display through mode transition, with no transient source.
        page.check('input[value=approved]')
        expect(page.locator('#status')).to_have_text('Approved edits')
        page.evaluate("""()=>{
            window.leaked=false;
            new MutationObserver(()=>{if(document.getElementById('captions').textContent.includes('sister'))window.leaked=true})
              .observe(document.getElementById('captions'),{subtree:true,childList:true})
        }""")
        page.click('#view');assert 'my sister' not in page.locator('body').text_content()
        page.check('input[value=approved]');expect(page.locator('#status')).to_have_text('Approved edits')
        assert not page.evaluate("window.leaked")
        assert 'OFFSCREEN' not in page.locator('body').text_content()
        page.evaluate("document.querySelector('video').currentTime=0")
        expect(page.locator('#captions')).to_have_text('')
        assert 'my sister' not in page.locator('body').text_content()
        page.evaluate("document.querySelector('video').currentTime=14.6")
        expect(page.locator('#captions')).to_have_text('The only witness was')
        page.evaluate("document.querySelector('video').play()")
        expect(page.locator('#captions')).to_have_text('my sister.')
        page.evaluate("document.querySelector('video').pause()")
        page.evaluate("document.querySelector('video').currentTime=13.5")
        expect(page.locator('#captions')).to_have_text('The only witness was')
        page.evaluate("document.querySelector('video').currentTime=33")
        expect(page.locator('#captions')).to_have_text('I stopped to get a coffee.')
        page.evaluate("document.querySelector('video').currentTime=64")
        expect(page.locator('#captions')).to_have_text('[OFFSCREEN] The train is leaving.')
        page.evaluate("document.querySelector('video').currentTime=13.5")
        expect(page.locator('#captions')).to_have_text('The only witness was')
        page.keyboard.press('Alt+o');expect(page.locator('#captions')).to_have_text('The only witness was my sister.')
        page.set_viewport_size({'width':640,'height':520})
        assert page.evaluate("document.body.scrollWidth<=innerWidth")
        page.set_input_files('#track','fixtures/witness.srt')
        expect(page.locator('#trackState')).to_contain_text('1 cues')
        page.click('#edit');page.click('button[value=ok]')
        page.get_by_text('Word matches and drift',exact=True).click()
        page.set_input_files('#evidence','fixtures/witness.words.json')
        expect(page.locator('#status')).to_contain_text('stale_source')
        page.fill('#edition','fixture-v1')
        page.set_input_files('#evidence','fixtures/witness.words.json')
        expect(page.locator('#hints')).to_contain_text('15.090–15.110')
        expect(page.locator('#regions')).to_contain_text('0 ms')
        expect(page.locator('#approve')).to_be_disabled()
        page.fill('#mark','15.100');page.click('#approve')
        with page.expect_download() as d:page.click('#export')
        assert Path(d.value.path()).read_bytes()==Path('fixtures/expected.srt').read_bytes()
        page.click('#view')
        assert not page.locator('#hints').text_content() and not page.locator('#regions').text_content()
        print('PASS wrong-edition refusal, timing range, no automatic approval, cleared review')
        assert not errors and not outside
        print('PASS',channel,b.version,'playback, locks, history, import/export, compare A/B, ordinary pause, label, Original, narrow viewport, native golden')
    except Exception:
        # Retain the failure while collecting only timing and player state on fixtures.
        try:
            state=page.evaluate('''() => {
                const v=document.querySelector("video");
                return {clock:v.currentTime, paused:v.paused, seeking:v.seeking,
                        readyState:v.readyState, original:document.querySelector("input[value=original]").checked,
                        status:document.querySelector("#status").textContent,
                        droppedFrames:v.getVideoPlaybackQuality?.().droppedVideoFrames};
            }''')
            print("Playback failure",channel,json.dumps(state),flush=True)
        except Exception:
            print("Player state unavailable",flush=True)
        raise
    finally:
        print(channel,b.version,'errors',errors,messages,'web requests',outside)
        page.close()
        b.close()
if __name__=='__main__':
    failed=0
    with sync_playwright() as p:
        for browser in sys.argv[1:] or ['chrome','msedge']:
            try:run(p,browser)
            except Exception:traceback.print_exc();failed+=1
    sys.exit(failed)


