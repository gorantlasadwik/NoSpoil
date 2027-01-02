"""Local playback through an installed native host. Uses fresh profiles only.
The page and its silent soundtrack are synthesized locally, including all service routes.
"""
import base64, hashlib, io, json, os, subprocess, sys, tempfile, time, wave, winreg, zipfile
from pathlib import Path
from html import escape
from playwright.sync_api import sync_playwright,expect
from platform_cases import CASES

controls="--controls" in sys.argv
bundle=Path("build/NoSpoil-sync-local.zip")
buffer=io.BytesIO()
with wave.open(buffer,"wb") as w:
    w.setparams((1,2,8000,0,"NONE",""))
    w.writeframes(bytes(60*16000))
silence=base64.b64encode(buffer.getvalue()).decode()
srt=b"1\n00:00:00,000 --> 00:00:07,000\nStart\n\n2\n00:00:08,000 --> 00:00:12,000\nAfter seek\n"

def control(pw,browser,exe):
    vendor="Microsoft\\Edge" if browser=="edge" else "Google\\Chrome"
    key="Software\\"+vendor+"\\NativeMessagingHosts\\org.nospoil.clock"
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,key):
            raise RuntimeError("Existing clock registration, leaving it alone")
    except FileNotFoundError:pass
    with tempfile.TemporaryDirectory() as work:
        root=Path(work)
        with zipfile.ZipFile(bundle) as z:z.extractall(root)
        folder=root/"companion"
        helper=root/"clock/NoSpoilClock.exe"
        ctx=pw.chromium.launch_persistent_context(root/"profile",headless=False,executable_path=exe,
             args=["--enable-unsafe-extension-debugging","--disable-background-networking",
                "--enable-features=HardwareMediaKeyHandling","--window-position=-3000,0",
                "--disable-extensions-except="+str(folder),"--load-extension="+str(folder)])
        def register(action,target):
            subprocess.run([str(helper),action,target,eid],check=True,capture_output=True)
        installed=[]
        try:
            page=ctx.pages[0]
            page.set_default_timeout(6000)
            if not ctx.service_workers:ctx.wait_for_event("serviceworker",timeout=6500)
            cdp=ctx.browser.new_browser_cdp_session()
            eid=next(e["id"] for e in cdp.send("Extensions.getExtensions")["extensions"]
                     if e["name"].startswith("NoSpoil Companion"))
            print(browser,ctx.browser.version,flush=True)
            targets=[browser]
            if "--dual" in sys.argv:
                other="edge" if browser=="chrome" else "chrome"
                otherkey=key.replace(vendor,"Microsoft\\Edge" if other=="edge" else "Google\\Chrome")
                try:
                    with winreg.OpenKey(winreg.HKEY_CURRENT_USER,otherkey):raise RuntimeError("Already registered")
                except FileNotFoundError:pass
                targets.append(other)
            for target in targets:
                register("install",target)
                installed.append(target)
            for i,(host,path,brand,label) in enumerate(CASES):
                if "--netflix" in sys.argv and brand!="Netflix":continue
                url="https://"+host+path
                def fixture(route):
                    if route.request.url!=url:return route.abort()
                    if controls:
                        route.fulfill(content_type="text/html",body=f"""<!doctype html><meta charset="utf-8">
                        <title>{escape(label)}</title>
                        <button onclick="this.textContent='Pause'">Play</button>
                        <div role="slider" aria-valuemin="0" aria-valuemax="60" aria-valuenow="1" aria-label="Video position in seconds" tabindex="0">Seek</div>
                        <script>
                        const btn=document.querySelector("button"), slider=document.querySelector("[role=slider]");
                        const media={{pause(){{btn.textContent="Play"}},play(){{btn.textContent="Pause"}},
                          set currentTime(t){{slider.setAttribute("aria-valuenow",t.toFixed(1))}},get currentTime(){{return Number(slider.getAttribute("aria-valuenow"))}},playbackRate:1}};
                        const update=setInterval(()=>{{if(btn.textContent==="Pause")media.currentTime+=.1}},100)
                        </script>""")
                        return
                    route.fulfill(content_type="text/html",body=f"""<!doctype html><meta charset=utf-8>
                    <title>{escape(label)}</title><button>Start local fixture</button>
                    <audio src="data:audio/wav;base64,{silence}"></audio>
                    <script>
                    const media=document.querySelector('audio');
                    document.querySelector("button").onclick=async()=>{{
                      navigator.mediaSession.metadata=new MediaMetadata({{title:"Fixture Film 2020"}});
                      await media.play()
                    }}
                    </script>""")
                page.route("**/*",fixture)
                page.goto(url,wait_until="domcontentloaded")
                page.click("button")
                page.wait_for_function("()=>media.currentTime>0")
                page.bring_to_front()
                target=next(t['targetId'] for t in cdp.send('Target.getTargets',dict(filter=[dict(type='tab')]))['targetInfos'] if t['type']=='tab' and t['url']==page.url)
                with ctx.expect_page(timeout=6500) as opened:
                    cdp.send("Extensions.triggerAction",dict(id=eid,targetId=target))
                panel=opened.value
                panel.set_default_timeout(6000)
                expect(panel.locator("#autoClock")).to_be_visible()
                expect(panel.locator("#autoClock")).to_be_checked()
                if "--trace-clock" in sys.argv:
                    panel.evaluate("""()=>{window.historyTest=[];const old=clockSample; clockSample=(r,m)=>{old(r,m);historyTest.push([m,clock])}}""")
                panel.set_input_files("#file",dict(name="test.srt",mimeType="text/plain",buffer=srt))
                try:
                    panel.wait_for_function("()=>remote?.sample?.state==='playing'",timeout=9500)
                    panel.click("#show")
                    expect(panel.locator("#caption")).to_have_text("Start")
                    page.evaluate("media.pause(); media.currentTime=9")
                    panel.wait_for_function("()=>remote?.sample?.state==='paused'&&Math.abs(clock-9)<.5")
                    expect(panel.locator("#caption")).to_have_text("After seek")
                    if controls:
                        assert panel.evaluate("remote.measured&&!remote.estimated")
                        page.evaluate("media.play()")
                        panel.wait_for_function("()=>remote?.sample?.state==='playing'&&clock>9.3")
                        if brand=="ZEE5":
                            page.evaluate("clearInterval(update)")
                            panel.wait_for_function("()=>!remote")
                            expect(panel.locator("#clockStatus")).to_contain_text("stopped updating")
                        if brand=="Netflix":
                            page.evaluate("document.body.append(btn.cloneNode(true))")
                            panel.wait_for_function("()=>!remote?.sample")
                            expect(panel.locator("#caption")).to_have_text("")
                    else:
                        page.evaluate("media.playbackRate=1.5;media.play()")
                        panel.wait_for_function("()=>remote?.sample?.state==='playing'&&remote.sample.rate===1.5&&clock>9.1")
                    assert panel.evaluate("!$('reference').files.length&&!$('wave').files.length&&!linked")
                    panel.click("#stop")
                    assert panel.evaluate("!remote&&!raw")
                except Exception:
                    print("Clock status",panel.locator("#clockStatus").text_content(),panel.locator("#state").text_content(),panel.locator("#time").text_content(),flush=True)
                    if "--trace-clock" in sys.argv:
                        print(page.evaluate("media.currentTime"),panel.evaluate("historyTest.slice(-4)"),flush=True)
                    subprocess.run(["build/ClockFixture.exe","diagnose"])
                    raise
                panel.close()
                page.evaluate("media.pause()")
                page.unroute("**/*",fixture)
                print("PASS",browser,host,brand,"no media session, accessible slider, pause, seek, resume" if controls else "automatic native playback, pause, seek, resume 1.5x, SRT only",flush=True)
                if "--one" in sys.argv:break
        finally:
            try:ctx.close()
            finally:
                for target in installed:register("remove",target)
        print("PASS temporary registration removed",browser,flush=True)

print("Bundle",hashlib.sha256(bundle.read_bytes()).hexdigest(),flush=True)
with sync_playwright() as pw:
    if "--edge" not in sys.argv:
        control(pw,"chrome",Path(os.environ['LOCALAPPDATA'])/'ms-playwright/chromium-1248/chrome-win64/chrome.exe')
    if "--chrome" not in sys.argv:
        control(pw,"edge",Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"))
