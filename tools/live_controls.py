"""Signed-out, rendered public pages. Browser accessibility observations only.
No script runs on behalf of NoSpoil on these pages. Never read account state,
intercept player traffic, access playback APIs or persist service content.
"""
from pathlib import Path
import sys,os,re,hashlib,zipfile,tempfile,json
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect, Error

package=Path("build/NoSpoil-companion-local.zip")
pages={
    "YouTube": "https://www.youtube.com/watch?v=OHOpb2fS-cM",
    "JioHotstar": "https://www.hotstar.com/in/movies/baaghi-2/1000213089/watch",
    "Netflix": "https://www.netflix.com/in/title/81476453",
    "Prime Video": "https://www.primevideo.com/detail/0KQU5V0T0FGF8L5L368NKW6INT",
    "ZEE5": "https://www.zee5.com/movies/details/hanu-man/0-0-1z5531939",
    "JioCinema": "https://www.jiocinema.com/",
    "SonyLIV": "https://www.sonyliv.com/movies/puzhu-hindi-1000170985",
    "Airtel Xstream Play": "https://www.airtelxstream.in/movies/parivarik-manuranjan/SONYLIV_VOD_MOVIE_1090553606",
    "aha": "https://www.aha.video/movies/colour-photo",
    "hoichoi": "https://hoichoi.tv/en/movies/watch-killbill-society-bengali-movie-on-hoichoi",
    "Sun NXT": "https://www.sunnxt.com/telugu-movie-nilakanta-2026/detail/243545",
    "MX Player": "https://www.mxplayer.in/movie/watch-kee-hindi-dubbed-movie-online-7e56e209972f13483b535c00e7043e26"
}
titles=["Tears of Steel","baaghi 2","RRR","Kalki 2898 AD","HanuMan 2024","","Puzhu","Parivarik ManuRanjan 2026","Colour Photo 2020","Killbill Society","Nilakanta","Kee"]
expected=dict(zip(pages,titles,strict=True))
# Only retain yes/no labels for controls. An accessible button alone is
# insufficient to claim that playback or a third-party integration works.
def visible_controls(ctx,page):
    ax=ctx.new_cdp_session(page)
    try:
        buttons=set()
        for item in ax.send("Accessibility.getFullAXTree")["nodes"]:
            if item.get("ignored") or item.get("role",{}).get("value")!="button":continue
            name=item.get("name",{}).get("value","").strip().lower()
            for key,pattern in {"settings":r"(?:(?:video|playback|player) )?settings(?: \(.+\))?",
              "play":r"(?:play|pause)(?: \(.+\))?","fullscreen":r"(?:(?:enter|exit) )?full ?screen(?: \(.+\))?",
              "captions":r"(?:subtitles|closed captions|subtitles/closed captions)(?: .+)?",
              "access":r"sign in|log ?in|subscribe(?: .*)?|join now","nosp":r"nosp(oil)? subtitles"}.items():
                if re.fullmatch(pattern,name):buttons.add(key)
        return sorted(buttons)
    finally:ax.detach()

def native_settings(ctx,page):
    # Test harness only. Click the visible public Settings button via mouse
    # and dismiss its menu, without choosing or changing an option.
    ax=ctx.new_cdp_session(page)
    try:
        def snapshot():
            return ax.send("Accessibility.getFullAXTree")["nodes"]
        def gear(nodes):
            return [n for n in nodes if n.get("role",{}).get("value")=="button"
                    and n.get("name",{}).get("value","").casefold()=="settings" and not n.get("ignored")]
        def opened(nodes):
            return (any(p["name"]=="expanded" and p["value"].get("value") is True
                        for n in gear(nodes) for p in n.get("properties",[]))
                    or any(n.get("role",{}).get("value") in ("menuitem","menuitemcheckbox")
                        and re.match(r"^(quality|playback speed|ambient mode|subtitles)",n.get("name",{}).get("value",""),re.I)
                        for n in nodes if not n.get("ignored")))
        page.bring_to_front()
        page.mouse.move(405,370)
        page.wait_for_timeout(400)
        before=snapshot()
        targets=gear(before)
        if len(targets)!=1 or opened(before):return "unavailable"
        box=ax.send("DOM.getBoxModel",{"backendNodeId":targets[0]["backendDOMNodeId"]})["model"]
        x,y=box["border"][:2]
        if not 15<=box["width"]<=90 or not 15<=box["height"]<=90:return "unavailable"
        page.mouse.click(x+box["width"]/2,y+box["height"]/2)
        page.wait_for_timeout(800)
        shown=opened(snapshot())
        page.keyboard.press("Escape")
        page.wait_for_timeout(450)
        return "opened-closed" if shown and not opened(snapshot()) else "unconfirmed"
    finally:ax.detach()

def context_menu(ctx,cdp,page,brand):
    """Invoke only the extension's named browser menu in this disposable profile."""
    import comtypes.client,win32gui,win32process
    comtypes.client.GetModule("UIAutomationCore.dll")
    from comtypes.gen import UIAutomationClient as ui
    api=comtypes.client.CreateObject(ui.CUIAutomation,interface=ui.IUIAutomation)
    pid=next(e["id"] for e in cdp.send("SystemInfo.getProcessInfo")["processInfo"] if e["type"]=="browser")
    label="Open NoSpoil for "+brand
    cond=api.CreateAndCondition(api.CreatePropertyCondition(ui.UIA_NamePropertyId,label),
                                api.CreatePropertyCondition(ui.UIA_ControlTypePropertyId,ui.UIA_MenuItemControlTypeId))
    def find():
        handles=[]
        def collect(h,_):
            if win32process.GetWindowThreadProcessId(h)[1]==pid and win32gui.IsWindowVisible(h):
                handles.append(h)
            return True
        win32gui.EnumWindows(collect,None)
        for h in handles:
            root=api.ElementFromHandle(h)
            item=root.FindFirst(ui.TreeScope_Descendants,cond)
            if item and item.CurrentProcessId==pid:return item
    for region,x,y in [("center",430,360),("edge",18,492)]:
        page.bring_to_front()
        page.wait_for_timeout(400)
        page.mouse.click(x,y,button="right")
        for _ in range(6):
            page.wait_for_timeout(240)
            item=find()
            if item:
                with ctx.expect_page(timeout=8000) as opened:
                    item.GetCurrentPattern(ui.UIA_InvokePatternId).QueryInterface(ui.IUIAutomationInvokePattern).Invoke()
                return opened.value,region
        page.keyboard.press("Escape")
    return None,"unavailable"

def inspect(ctx,cdp,ext,brand,url):
    page=ctx.new_page()
    panel=None
    report=dict(service=brand,activated=False,mini=False)
    try:
        response=page.goto(url,wait_until="domcontentloaded",timeout=45000)
        report["http"]=response.status if response else 0
        if not response or not response.ok:return report
        page.wait_for_timeout(5000)
        destination=brand
        if urlsplit(page.url).hostname!=urlsplit(url).hostname:
            if brand=="MX Player" and urlsplit(page.url).hostname=="www.primevideo.com":
                destination="Prime Video"
                report["redirect"]=destination
            else:
                report["redirect"]="other"
                return report
        page.bring_to_front()
        page.mouse.move(435,380)
        page.wait_for_timeout(450)
        report["controls"]=visible_controls(ctx,page)
        assert "nosp" not in report["controls"]
        tabs=cdp.send("Target.getTargets",dict(filter=[dict(type="tab")]))["targetInfos"]
        target=next((t["targetId"] for t in tabs if t["type"]=="tab" and t["url"]==page.url),None)
        if not target:return report
        if "--menus" in sys.argv:
            panel,report["contextMenu"]=context_menu(ctx,cdp,page,destination)
            if not panel:return report
        else:
            with ctx.expect_page(timeout=8500) as event:
                cdp.send("Extensions.triggerAction",dict(id=ext,targetId=target))
            panel=event.value
        panel.set_default_timeout(6500)
        panel.wait_for_load_state()
        assert panel.url.startswith("chrome-extension://"+ext+"/companion.html?tab=")
        expect(panel.locator("#quickStatus")).to_contain_text(destination)
        expect(panel.locator("#quick")).to_have_text("Search by tab title")
        report["activated"]=True
        # A watch tab can still be applying the provider's first title.
        # Start only after stable snapshots, without inspecting page scripts.
        previous=None
        stable=0
        for _ in range(25):
            observed=panel.evaluate("async()=>{const t=await chrome.tabs.get(tabId);return [t.title,t.url,t.status]}")
            stable=stable+1 if previous==observed and observed[2]=="complete" else 0
            if stable>=3:break
            previous=observed
            panel.wait_for_timeout(450)
        report["settled"]=stable>=3
        if "--menus" in sys.argv:
            assert panel.evaluate("!linked&&!tabSelection&&!$('query').value")
            report["noLookup"]=True
            return report
        sent=[]
        panel.route("https://**/*",lambda r:(sent.append(1),r.abort()))
        panel.evaluate("""()=>{
          window.calls=0;
          for(const [obj,key] of [[chrome.scripting,'executeScript'],[chrome.runtime,'sendNativeMessage']]){
            const deny=()=>{calls++;throw Error("denied")};obj[key]=deny;if(obj[key]!==deny)throw Error("guard")
          }
        }""")
        panel.uncheck("#auto")
        panel.click("#tabTitle")
        panel.wait_for_function("()=>!!tabSelection||$('notice').textContent.includes('No clear movie')")
        value=panel.locator("#query").input_value()
        report["title"]="withheld" if not value else ("match" if value.casefold()==expected[brand].casefold() else "unexpected")
        if "--diagnose" in sys.argv:
            print("LOCAL",brand,repr(value[:105]),repr(panel.evaluate("async()=> (await chrome.tabs.get(tabId)).title")[:150]),flush=True)
        panel.click("#float")
        panel.wait_for_function("()=>!!floating&&!floating.closed&&floating.document.querySelector('#play')")
        assert panel.evaluate("floating.document.querySelector('strong').textContent")=="NoSpoil · "+destination
        assert not sent and not panel.evaluate("linked||calls")
        report["mini"]=True
        if brand=="YouTube" and "settings" in report["controls"]:
            report["nativeGear"]=native_settings(ctx,page)
            report["stillOpen"]=panel.evaluate("!!floating&&!floating.closed")
            assert not panel.evaluate("linked||calls")
            if not report["stillOpen"]:
                report["stale"]=panel.evaluate("$('notice').textContent.includes('Tab changed')")
                report["mini"]=False
        panel.click("#stop")
        panel.wait_for_function("()=>!floating&&!tabSelection&&!linked")
        assert not sent and not panel.evaluate("calls")
        report["cleared"]=True
        return report
    except Error as e:
        report["error"]=type(e).__name__
        return report
    finally:
        if panel and not panel.is_closed():panel.close()
        if not page.is_closed():page.close()

def run(pw,exe):
    with tempfile.TemporaryDirectory() as td:
        addon=Path(td)/"extension"
        with zipfile.ZipFile(package) as z:
            manifest=json.loads(z.read("manifest.json"))
            assert not manifest.get("host_permissions") and not manifest.get("content_scripts")
            z.extractall(addon)
        ctx=pw.chromium.launch_persistent_context(Path(td)/"profile",executable_path=exe,headless="--menus" not in sys.argv,
            args=[*(["--force-renderer-accessibility"] if "--menus" in sys.argv else []),"--enable-unsafe-extension-debugging","--disable-background-networking","--mute-audio",
                  "--autoplay-policy=user-gesture-required",f"--disable-extensions-except={addon}",f"--load-extension={addon}"])
        try:
            cdp=ctx.browser.new_browser_cdp_session()
            if not ctx.service_workers:ctx.wait_for_event("serviceworker",timeout=9500)
            ext=next(i["id"] for i in cdp.send("Extensions.getExtensions")["extensions"] if i["name"]=="NoSpoil Companion")
            print(ctx.browser.version,hashlib.sha256(package.read_bytes()).hexdigest(),flush=True)
            for brand,url in pages.items():
                if "--one" in sys.argv and brand!=sys.argv[sys.argv.index("--one")+1]:continue
                row=inspect(ctx,cdp,ext,brand,url)
                print(json.dumps(row),flush=True)
        finally:ctx.close()

if __name__=="__main__":
    with sync_playwright() as pw:
        if "--edge" not in sys.argv:
            run(pw,Path(os.environ["LOCALAPPDATA"])/"ms-playwright/chromium-1248/chrome-win64/chrome.exe")
        if "--chromium" not in sys.argv:
            run(pw,Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"))
