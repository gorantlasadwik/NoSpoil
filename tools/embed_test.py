"""Browser check of the separate YouTube IFrame API viewer. --live uses Google's documented sample."""
from playwright.sync_api import sync_playwright, expect
from pathlib import Path
from urllib.parse import urlsplit
import hashlib, subprocess, sys

package=Path("build/NoSpoil-embed-local.pyz")
example="M7lc1UVf-VE"
api="https://www.youtube.com/iframe_api"
local_api="""window.t=1;window.state=2;window.video=location.hash.slice(1);
window.YT={Player:class {
 constructor(element,opts){document.getElementById(element).textContent="Controlled clock";setTimeout(opts.events.onReady,10)}
 getCurrentTime(){return t}
 getPlayerState(){return state}
 getDuration(){return 60}
 getVideoUrl(){return "https://www.youtube.com/watch?v="+video}
}};
onYouTubeIframeAPIReady();"""
sample=b'1\n00:00:00,500 --> 00:00:02,000\nFirst private phrase\n\n2\n00:00:02,000 --> 00:00:04,000\nSecond private phrase\n'


def test(pw,url,channel,live):
    b=pw.chromium.launch(channel=channel,headless=True,args=['--mute-audio','--disable-background-networking'])
    try:
        p=b.new_page(viewport={"width":1050,"height":950})
        p.set_default_timeout(8000)
        blocked=[];errors=[];requests=[]
        p.on("pageerror",lambda e:errors.append(str(e)[:100]))
        def route(r):
            u=r.request.url
            if urlsplit(u).hostname=="127.0.0.1":
                assert r.request.method=="GET" and not urlsplit(u).query
                r.continue_()
            elif u==api or live:
                requests.append(urlsplit(u).hostname)
                if live:r.continue_()
                else:r.fulfill(content_type="text/javascript",body=local_api)
            else:
                blocked.append(urlsplit(u).hostname)
                r.abort()
        p.route("**/*",route)
        p.goto(url)
        p.fill("#url","https://www.youtube.com.invalid/watch?v="+example)
        p.click("form button")
        expect(p.locator("#message")).not_to_be_empty()
        assert not requests and not blocked
        p.fill("#url","https://www.youtube.com/watch?v="+example+"&list=ignored")
        p.click("form button")
        if live:
            print("LIVE",channel,b.version,"official sample",example,flush=True)
            expect(p.locator("#clock")).to_have_text("Waiting for playback",timeout=25000)
            assert requests and any("/embed/" in f.url for f in p.frames)
            # Locally authored timing probes, no transcript or media download.
            track = (b"1\n00:00:00,000 --> 00:00:04,000\nNoSpoil - first timing check\n\n"
                     b"2\n00:00:04,000 --> 00:00:22,000\nNoSpoil - second timing check\n")
            p.set_input_files("#file",dict(name="check.srt",mimeType="text/plain",buffer=track))
            expect(p.locator("#toggle")).to_be_enabled()
            p.click("#toggle")
            expect(p.locator("#caption")).to_be_empty()
            rect=p.locator("#screen iframe").bounding_box()
            def click_video():
                p.mouse.click(rect["x"]+rect["width"]/2,rect["y"]+rect["height"]/2)
            click_video()
            expect(p.locator("#clock")).to_have_text("Following video",timeout=22000)
            expect(p.locator("#caption")).to_have_text("NoSpoil - first timing check")
            now=p.evaluate("at")
            expect(p.locator("#caption")).to_have_text("NoSpoil - second timing check",timeout=11000)
            later=p.evaluate("at")
            assert now<4<=later<5.5
            click_video()
            expect(p.locator("#clock")).to_have_text("Paused")
            paused=p.evaluate("at")
            p.wait_for_timeout(550)
            assert abs(p.evaluate("at")-paused)<.15
            assert p.locator(".strip").bounding_box()["y"]>=rect["y"]+rect["height"]
            p.screenshot(path="build/local-checks/youtube-"+channel+".png",full_page=True)
            click_video()
            expect(p.locator("#clock")).to_have_text("Following video")
            p.wait_for_function("t=>at>t+0.4",arg=paused,timeout=5500)
            resumed=p.evaluate("at")
            p.click("#toggle")
            expect(p.locator("#caption")).to_be_empty()
            p.click("#stop")
            expect(p.locator("#screen iframe")).to_have_count(0)
            assert p.evaluate("!cues.length&&!enabled&&!frame")
            print("PASS",channel,"live documented player clock, SRT transition, pause, resume, hide, stop",
                  *[round(t,3) for t in [now,later,paused,resumed]],flush=True)
            return
        expect(p.locator("#clock")).to_have_text("Paused")
        frame=p.frames[1]
        assert frame.evaluate("location.origin")!=p.evaluate("location.origin")
        assert frame.evaluate("()=>{try{return !parent.document}catch{return true}}")
        checks=('1\n00:00:04,000 --> 00:00:06,000\nWhat did she buy?\n\n'
                '2\n00:00:06,000 --> 00:00:08,000\nShe bought glass slippers.\n\n'
                '3\n00:00:08,000 --> 00:00:10,000\nఆమె ఏం కొంది?\n\n'
                '4\n00:00:10,000 --> 00:00:12,000\nఆమె వెండి కిరీటం కొంది.\n\n'
                '5\n00:00:12,000 --> 00:00:14,000\nWhat did he find in the vault?\n\n'
                '6\n00:00:14,000 --> 00:00:16,000\nHe found a second passport.\n')
        p.set_input_files("#file",dict(name="review.srt",mimeType="text/plain",buffer=checks.encode()))
        expect(p.locator("#review")).to_be_enabled()
        assert "slippers" not in p.text_content("body")
        p.click("#review")
        expect(p.locator("#confirm")).to_be_visible()
        p.click("#cancel")
        assert "slippers" not in p.text_content("body")
        p.click("#review")
        p.click("#reveal")
        expect(p.locator("#example mark")).to_have_text("glass slippers.")
        p.click("#next")
        expect(p.locator("#example mark")).to_have_text("వెండి కిరీటం")
        p.click("#next")
        expect(p.locator("#example mark")).to_have_text("a second passport.")
        p.keyboard.press("Escape")
        assert "passport" not in p.text_content("body")
        assert p.evaluate("!enabled&&shift===0")
        from clock_fixture import youtube
        youtube(p,frame,channel)
        print("PASS",channel,"isolated automatic scan, English and Telugu, WASM context, confirmation, cancel, Escape",flush=True)
        p.set_input_files("#file",dict(name="owned.srt",mimeType="text/plain",buffer=sample))
        expect(p.locator("#toggle")).to_be_enabled()
        expect(p.locator("#caption")).to_be_empty()
        p.click("#toggle")
        expect(p.locator("#caption")).to_have_text("First private phrase")
        assert "Second private" not in p.inner_text("body")
        assert p.evaluate("document.querySelector('#screen').getBoundingClientRect().bottom<=document.querySelector('.strip').getBoundingClientRect().top")
        frame.evaluate("t=2.25;state=1")
        expect(p.locator("#caption")).to_have_text("Second private phrase")
        p.click("#later")
        expect(p.locator("#caption")).to_have_text("First private phrase")
        frame.evaluate("state=3")
        expect(p.locator("#caption")).to_be_empty()
        frame.evaluate("state=2;t=3")
        expect(p.locator("#caption")).to_have_text("Second private phrase")
        frame.evaluate("t=1.25")
        expect(p.locator("#caption")).to_have_text("First private phrase")
        p.keyboard.press("Alt+o")
        expect(p.locator("#caption")).to_be_empty()
        p.click("#toggle")
        p.set_viewport_size({"width":320,"height":800})
        assert p.evaluate("document.body.scrollWidth<=innerWidth")
        p.screenshot(path="build/local-checks/embed-"+channel+".png",full_page=True)
        p.evaluate(Path("research/lab/a11y/node_modules/axe-core/axe.min.js").read_text("utf8"))
        for w in (320, 768, 1366):
            p.set_viewport_size({"width":w,"height":768})
            p.locator("#options").focus()
            p.keyboard.press("Enter")
            expect(p.locator("#choices")).to_be_hidden()
            p.keyboard.press("Space")
            expect(p.locator("#choices")).to_be_visible()
            p.locator("#review").focus()
            p.keyboard.press("Enter")
            expect(p.locator("#cancel")).to_be_focused()
            p.keyboard.press("Escape")
            expect(p.locator("#review")).to_be_focused()
            p.keyboard.press("Enter")
            p.keyboard.press("Tab")
            expect(p.locator("#reveal")).to_be_focused()
            p.keyboard.press("Enter")
            expect(p.locator("#done")).to_be_focused()
            assert p.evaluate("document.body.scrollWidth<=innerWidth")
            result=p.evaluate("""async()=>{
              const report=await axe.run(document,{iframes:false});
              return {checks:report.passes.length, violations: report.violations.map(v=>[v.id,v.nodes.map(n=>n.target)])}
            }""")
            print("axe",channel,w,result,flush=True)
            assert not result["violations"] and result["checks"]>20,result
            p.keyboard.press("Escape")
            expect(p.locator("#review")).to_be_focused()
        print("PASS",channel,"keyboard disclosure, focus return and outer-document axe 320/768/1366",flush=True)
        frame.evaluate("clearInterval(timer)")
        expect(p.locator("#caption")).to_be_empty()
        expect(p.locator("#clock")).to_have_text("Clock unavailable")
        p.evaluate("window.postMessage({id:'M7lc1UVf-VE',state:'playing',at:2,duration:60},location.origin)")
        p.wait_for_timeout(200)
        expect(p.locator("#caption")).to_be_empty()
        frame.evaluate("video='other';sample()")
        expect(p.locator("#screen iframe")).to_have_count(0)
        assert p.evaluate("!cues.length&&!enabled&&!frame")
        p.click("form button")
        expect(p.locator("#clock")).to_have_text("Paused")
        p.set_input_files("#file",dict(name="bad.srt",mimeType="text/plain",buffer=b"bad"))
        expect(p.locator("#ready")).to_contain_text("Use a valid")
        p.click("#stop")
        assert not p.input_value("#url") and not blocked and not errors and len(requests)==2,(errors,blocked,requests)
        print("PASS",channel,b.version,"controlled API, separation, playback, seek, pause, offset, hide, narrow viewport, stale clock, spoof refusal, identity loss, invalid file, stop",flush=True)
    finally:
        b.close()


if __name__=="__main__":
    print("Embed",hashlib.sha256(package.read_bytes()).hexdigest(),flush=True)
    server=subprocess.Popen([sys.executable,str(package)],stdout=subprocess.PIPE,text=True)
    try:
        url=server.stdout.readline().strip()
        assert url.startswith("http://127.0.0.1:")
        with sync_playwright() as pw:
            for channel in ("chrome","msedge"):
                test(pw,url,channel,False)
            if "--live" in sys.argv:
                for channel in ("chrome","msedge"):
                    test(pw,url,channel,True)
    finally:
        server.terminate()
        server.wait(timeout=10)
