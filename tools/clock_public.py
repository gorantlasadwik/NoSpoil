"""Signed-out integration checks through the installed Windows Sync host.
No site scripts, private player APIs, account actions or caption downloads.
"""
from pathlib import Path
import os,sys,hashlib,subprocess,winreg,tempfile,json,re
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright,expect,Error
from live_controls import pages,visible_controls

setup=Path("build/NoSpoilSetup.exe")
root=Path(os.environ["LOCALAPPDATA"])/"NoSpoilWindowsSync"
eid="llbdogkbjcpimbcifdcbbbfdcfhgmcdl"
keys=["Software\\"+v+r"\NativeMessagingHosts\org.nospoil.clock" for v in (r"Google\Chrome",r"Microsoft\Edge")]
def clean():
    if root.exists():raise RuntimeError("Existing setup. Leaving it alone.")
    for k in keys:
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,k):raise RuntimeError("Existing registration")
        except FileNotFoundError:pass

def activate(ctx,cdp,page):
    tab=next(t['targetId'] for t in cdp.send('Target.getTargets',dict(filter=[dict(type='tab')]))['targetInfos'] if t['type']=='tab' and t['url']==page.url)
    with ctx.expect_page(timeout=7000) as opened:
        cdp.send("Extensions.triggerAction",dict(id=eid,targetId=tab))
    panel=opened.value
    panel.set_default_timeout(5000)
    expect(panel.locator("#autoClock")).to_be_checked()
    return panel

def playback_button(ax,page,action="Play"):
    # Only on public YouTube watch pages and the Netflix signed-out title preview.
    for n in ax.send("Accessibility.getFullAXTree")["nodes"]:
        name=n.get("name",{}).get("value","")
        if n.get("ignored") or n.get("role",{}).get("value")!="button" or not re.fullmatch(action+r"(?: \(k\))?",name,re.I):continue
        try:
            box=ax.send("DOM.getBoxModel",{"backendNodeId":n["backendDOMNodeId"]})["model"]
        except Error:continue
        x,y=box["border"][:2]
        if not (0<=x<=1180 and 0<=y<=640 and 16<=box["width"]<=110 and 16<=box["height"]<=110):continue
        page.mouse.click(x+box["width"]/2,y+box["height"]/2)
        return True
    return False

def inspect(ctx,cdp,name,url):
    page=ctx.new_page()
    panel=None
    result=dict(service=name)
    try:
        response=page.goto(url,wait_until="domcontentloaded",timeout=28000)
        result["http"]=response.status if response else 0
        if not response or not response.ok:return result
        page.wait_for_timeout(4200)
        if urlsplit(url).hostname!=urlsplit(page.url).hostname:
            result["redirect"]=urlsplit(page.url).hostname
        isyt=name.startswith("YouTube")
        if "/shorts/" in url:result["short"]=urlsplit(page.url).path.startswith("/shorts/")
        page.mouse.move(430,355)
        controls=visible_controls(ctx,page)
        result["controls"]=controls
        if isyt or (name=="Netflix" and page.url==url and "captions" in controls):
            ax=ctx.new_cdp_session(page)
            def playing():
                names=[n.get("name",{}).get("value","") for n in ax.send("Accessibility.getFullAXTree")["nodes"]
                        if n.get("role",{}).get("value")=="button" and not n.get("ignored")]
                return any(re.fullmatch(r"Pause(?: \(k\))?",n,re.I) for n in names)
            page.bring_to_front()
            if name=="Netflix" and playing() and playback_button(ax,page,"Pause"):
                page.wait_for_timeout(650)
            if not playing():
                result["clicked"]=playback_button(ax,page)
                if isyt and not result["clicked"]:page.keyboard.press("k")
                page.wait_for_timeout(2300)
                if not playing() and isyt:
                    nodes=ax.send("Accessibility.getFullAXTree")["nodes"]
                    result["unavailableUI"]=any(re.search(r"video unavailable|sign in to confirm|isn.t available|playback error|this video is private",str(n.get("name",{}).get("value","")),re.I) for n in nodes if not n.get("ignored"))
            if isyt:
                for _ in range(12):
                    if playing():break
                    page.wait_for_timeout(500)
                page.wait_for_timeout(800)
            result["playingUI"]=playing()
            ax.detach()
        panel=activate(ctx,cdp,page)
        result["activated"]=True
        if isyt:result["offByDefault"]=panel.evaluate("!$('ytTools').hidden&&!$('ytGrant').checked&&!$('ytAudio').checked")
        if isyt:
            panel.evaluate("""async()=>{window.diff=[];const initial=await chrome.tabs.get(tabId);
              chrome.tabs.onUpdated.addListener((id,c,t)=>{if(id===tabId&&
                (c.status==='loading'||initial.url!==t.url||initial.title!==t.title)){
                const equalTitle=initial.title.replace(/^[^a-z0-9]+/i,'')===t.title?.replace(/^[^a-z0-9]+/i,'');
                window.diff.push({load:c.status==='loading',url:initial.url!==t.url,title:initial.title!==t.title,equalTitle})
              }})}""")
        if not isyt and "play" not in controls:
            result["status"]="no exposed player"
            return result
        # Original test markers every two seconds. No dialogue is read.
        def stamp(t):return f"00:{t//60:02}:{t%60:02},000"
        text="\n\n".join(f"{i+1}\n{stamp(2*i)} --> {stamp(2*i+2)}\nMarker {i}" for i in range(15 if result.get('short') else 90))
        panel.set_input_files("#file",dict(name="timing.srt",mimeType="text/plain",buffer=text.encode()))
        panel.wait_for_function("()=>remote?.sample?.state==='playing'",timeout=11000 if isyt or name=="Netflix" else 3600)
        result["source"]=panel.evaluate("remote.estimated?'estimate':remote.measured?'timeline':'session'")
        panel.click("#show")
        a=panel.evaluate("clock")
        panel.wait_for_function("t=>clock>t+.6",arg=a)
        result["advanced"]=True
        if isyt:
            page.bring_to_front()
            page.keyboard.press("k")
            panel.wait_for_function("()=>remote?.sample?.state==='paused'")
            paused=panel.evaluate("clock")
            page.wait_for_timeout(420)
            assert abs(panel.evaluate("clock")-paused)<.15
            result["paused"]=round(paused,2)
            if paused<(30 if result.get('short') else 180):
                expect(panel.locator("#caption")).to_have_text("Marker "+str(int(paused//2)))
                result["caption"]=True
            page.keyboard.press("ArrowRight")
            panel.wait_for_function("a=>clock>a+3",arg=paused)
            result["seek"]=round(panel.evaluate("clock"),2)
            page.keyboard.press("k")
            panel.wait_for_function("()=>remote?.sample?.state==='playing'")
            result["resumed"]=True
        if name=="Netflix" and result["source"]=="estimate":
            panel.fill("#anchorTime","7")
            panel.click("#anchorClock")
            panel.wait_for_function("()=>clock>=7&&clock<9")
            page.bring_to_front()
            page.mouse.move(410,320)
            ax=ctx.new_cdp_session(page)
            assert playback_button(ax,page,"Pause")
            panel.wait_for_function("()=>remote?.sample?.state==='paused'")
            paused=panel.evaluate("clock")
            page.wait_for_timeout(550)
            assert abs(panel.evaluate("clock")-paused)<.15
            result["held"]=round(paused,2)
            expect(panel.locator("#caption")).to_have_text("Marker "+str(int(paused//2)))
            assert playback_button(ax,page)
            panel.wait_for_function("a=>remote?.sample?.state==='playing'&&clock>a+.3",arg=paused)
            ax.detach()
            result["resumed"]=True
            result["status"]="PASS relative clock only"
        else:result["status"]="PASS"
    except (Error,AssertionError,StopIteration) as err:
        result["status"]=type(err).__name__
        network=re.search(r"net::ERR_[A-Z_]+",str(err))
        if network:result["network"]=network.group()
        if panel and not panel.is_closed():
            result["note"]=panel.locator("#clockStatus").text_content()[:100]
            result["state"]=panel.locator("#state").text_content()[:40]
            if isyt:result["changes"]=panel.evaluate("window.diff?.slice(-3)")
            result["changedTab"]=panel.locator("#notice").text_content().startswith("Tab changed")
    finally:
        if panel and not panel.is_closed():panel.close()
        if not page.is_closed():page.close()
    return result

def run(pw,engine):
    folder=root/"companion"
    exe=Path(os.environ["LOCALAPPDATA"])/"ms-playwright/chromium-1248/chrome-win64/chrome.exe" if engine=="chromium" else Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
    with tempfile.TemporaryDirectory() as d:
        ctx=pw.chromium.launch_persistent_context(d,headless=False,executable_path=exe,args=[
            "--enable-unsafe-extension-debugging","--disable-background-networking","--mute-audio",
            "--enable-features=HardwareMediaKeyHandling","--window-position=-3000,0",
            "--disable-extensions-except="+str(folder),"--load-extension="+str(folder)])
        try:
            if not ctx.service_workers:ctx.wait_for_event("serviceworker",timeout=7500)
            cdp=ctx.browser.new_browser_cdp_session()
            assert any(e["id"]==eid for e in cdp.send("Extensions.getExtensions")["extensions"])
            print(engine,ctx.browser.version,flush=True)
            targets={"YouTube API demo":"https://www.youtube.com/watch?v=M7lc1UVf-VE",
                     "YouTube Tears of Steel":pages["YouTube"],"YouTube Me at the zoo":"https://www.youtube.com/watch?v=jNQXAC9IVRw"}
            if "--services" in sys.argv:targets={n:u for n,u in pages.items() if n!="YouTube"}
            if "--preview" in sys.argv:targets["Netflix"]=pages["Netflix"]
            if "--retry" in sys.argv:
                targets={"YouTube API demo":targets["YouTube API demo"],"Netflix":pages["Netflix"],"MX Player":"https://www.mxplayer.in/"}
            shorts={"YouTube Short "+vid:"https://www.youtube.com/shorts/"+vid for vid in ("6-kJHF4h7_I","mvdt1A5MtmI","EwdEjWkpBKg")}
            if "--watch-shorts" in sys.argv:targets={"YouTube Tears of Steel":pages["YouTube"],**dict(list(shorts.items())[:2])}
            if "--shorts" in sys.argv:targets=dict(list(shorts.items())[:2])
            if "--short-only" in sys.argv:targets=dict(list(shorts.items())[2:])
            if "--settled" in sys.argv:targets={n:u for n,u in targets.items() if "demo" not in n}
            if "--tears" in sys.argv:targets={"YouTube Tears of Steel":pages["YouTube"]}
            if "--control-check" in sys.argv:targets={"Netflix":pages["Netflix"],"YouTube Tears of Steel":pages["YouTube"]}
            if "--netflix" in sys.argv:targets={"Netflix":pages["Netflix"]}
            for name,url in targets.items():
                print(json.dumps(inspect(ctx,cdp,name,url)),flush=True)
        finally:ctx.close()

if __name__=="__main__":
    clean()
    print("Setup",hashlib.sha256(setup.read_bytes()).hexdigest(),flush=True)
    subprocess.run([str(setup),"--install"],check=True)
    try:
        subprocess.run([str(setup),"--install"],check=True)
        for k in keys:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,k) as reg:
                config=json.loads(Path(winreg.QueryValue(reg,None)).read_bytes())
                assert config["allowed_origins"]==["chrome-extension://"+eid+"/"]
        print("PASS install, repeat install, two registrations and fixed ID",flush=True)
        with sync_playwright() as pw:
            run(pw,"edge" if "--edge" in sys.argv else "chromium")
    finally:
        subprocess.run([str(setup),"--remove"],check=True)
        clean()
        print("PASS uninstall and cleanup",flush=True)
