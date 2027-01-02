"""Signed-out, public service pages. Test the actual toolbar grant without player access."""
import hashlib
import sys
import os
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, expect, Error

pages = {
    "YouTube":"https://www.youtube.com/t/terms",
    "JioHotstar":"https://secure-media.hotstar.com/web-assets/prod/terms-production_IN.html",
    "Netflix":"https://help.netflix.com/legal/termsofuse",
    "Prime Video":"https://www.primevideo.com/help?nodeId=202095490",
    "aha":"https://www.aha.video/tc.html",
    "ZEE5":"https://helpcenter.zee5.com/portal/en/kb/articles/how-can-i-change-subtitle-language-or-switch-it-on-off"
}
catalog_mode="--titles" in sys.argv
if catalog_mode:
    pages={
      "YouTube": "https://www.youtube.com/watch?v=OHOpb2fS-cM",
      "JioHotstar": "https://www.hotstar.com/in/movies/baaghi-2/1000213089/watch",
      "Netflix": "https://www.netflix.com/in/title/81476453",
      "Prime Video": "https://www.primevideo.com/detail/0KQU5V0T0FGF8L5L368NKW6INT",
      "aha": "https://www.aha.video/movies/colour-photo",
      "ZEE5": "https://www.zee5.com/movies/details/hanu-man/0-0-1z5531939"
}
expected={
    "YouTube":"Tears of Steel","JioHotstar":"baaghi 2","Netflix":"RRR",
    "Prime Video":"Kalki 2898 AD","aha":"Colour Photo 2020","ZEE5":"HanuMan 2024",
    "SonyLIV":"Puzhu","Airtel Xstream Play":"Parivarik ManuRanjan 2026","Sun NXT":"Nilakanta",
    "MX Player":"","hoichoi":"","JioCinema":""
}
extra="--extended" in sys.argv
if extra or catalog_mode:
    pages.update({
        "SonyLIV":"https://www.sonyliv.com/movies/puzhu-hindi-1000170985",
        "Airtel Xstream Play":"https://www.airtelxstream.in/movies/parivarik-manuranjan/SONYLIV_VOD_MOVIE_1090553606",
        "Sun NXT":"https://www.sunnxt.com/telugu-movie-nilakanta-2026/detail/243545",
        "MX Player":"https://www.mxplayer.in/about",
        "hoichoi":"https://hoichoi.tv/about-us",
        "JioCinema":"https://www.jiocinema.com/"
    })
if extra and not catalog_mode:
    # Public service help, separate from the inaccessible about page in --titles.
    pages["hoichoi"]="https://help.hoichoi.tv/"
open_film="--open-film" in sys.argv
if open_film:
    pages={"YouTube":"https://www.youtube.com/watch?v=OHOpb2fS-cM"}
package = Path("build/NoSpoil-companion-local.zip")


def run(pw, exe):
    with tempfile.TemporaryDirectory() as td:
        folder = Path(td)/"addon"
        with zipfile.ZipFile(package) as z:
            z.extractall(folder)
        ctx = pw.chromium.launch_persistent_context(Path(td)/"profile", executable_path=exe, headless=True,
            args=["--enable-unsafe-extension-debugging","--disable-background-networking","--mute-audio",
                  f"--disable-extensions-except={folder}",f"--load-extension={folder}"])
        try:
            cdp = ctx.browser.new_browser_cdp_session()
            if not ctx.service_workers:
                ctx.wait_for_event("serviceworker", timeout=9000)
            worker = ctx.service_workers[0]
            for _ in range(60):
                if worker.evaluate("chrome.action.onClicked.hasListeners()"):
                    break
                ctx.pages[0].wait_for_timeout(100)
            ext = next(i["id"] for i in cdp.send("Extensions.getExtensions")["extensions"] if i["name"]=="NoSpoil Companion")
            print(ctx.browser.version,hashlib.sha256(package.read_bytes()).hexdigest(),flush=True)
            allowed = 0
            for brand,url in pages.items():
                page = ctx.new_page()
                try:
                    # Only the public document is needed. No account or stream.
                    page.route("**/*",lambda r: r.continue_() if r.request.is_navigation_request() and
                               r.request.frame == page.main_frame else r.abort())
                    try:
                        # Wait until navigation commits and the browser reports a loaded tab.
                        # A shortcut during navigation can lose its one-shot activeTab grant.
                        response = page.goto(url,wait_until="load",timeout=20000)
                    except Error:
                        print("UNAVAILABLE",brand,"navigation",flush=True)
                        continue
                    if not response or not response.ok or urlsplit(page.url).hostname != urlsplit(url).hostname:
                        print("UNAVAILABLE",brand,response.status if response else "no response",flush=True)
                        continue
                    page.bring_to_front()
                    tabs = cdp.send("Target.getTargets",dict(filter=[dict(type="tab")]))["targetInfos"]
                    target = next(t["targetId"] for t in tabs if t["type"]=="tab" and t["url"]==page.url)
                    with ctx.expect_page(timeout=8000) as event:
                        cdp.send("Extensions.triggerAction",dict(id=ext,targetId=target))
                    panel = event.value
                    panel.wait_for_load_state()
                    assert panel.url.startswith("chrome-extension://"+ext+"/companion.html?tab=")
                    print(brand,"activation",panel.evaluate("async()=>({serviceLabel,hasUrl:!!(await chrome.tabs.get(tabId)).url})"),flush=True)
                    try:
                        expect(panel.locator("#quick")).to_have_text("Search by tab title")
                    except AssertionError:
                        print("Not ready",brand,panel.evaluate("async()=>({serviceLabel,hasUrl:!!(await chrome.tabs.get(tabId)).url,notice:document.querySelector('#notice').textContent.slice(0,60)})"),flush=True)
                        raise AssertionError("missing title action") from None
                    assert panel.evaluate("serviceLabel") == brand
                    attempts = []
                    if open_film:
                        def check_catalog(route):
                            target=route.request.url
                            host=urlsplit(target).hostname
                            if (not host or host not in {"api.thesubtitledb.org","files.thesubtitledb.org",
                                "commons.wikimedia.org","archive.org","images-api.nasa.gov","images-assets.nasa.gov",
                                "download.blender.org"} and not host.endswith(".archive.org")
                                or "OHOpb2fS-cM" in target or "youtube.com" in target.lower()):
                                attempts.append("unexpected outbound request")
                                route.abort()
                            else:
                                route.continue_()
                        panel.route("https://**/*",check_catalog)
                    else:
                        panel.route("https://**/*",lambda r: (attempts.append(1),r.abort()))
                    # Guard only extension APIs. No scripts or DOM reads on service origins.
                    panel.evaluate("""()=>{
                      window.calls=0;
                      for(const [obj,key] of [[chrome.scripting,'executeScript'],[chrome.runtime,'sendNativeMessage']]){
                        const deny=()=>{calls++;throw Error('denied')};
                        obj[key]=deny;if(obj[key]!==deny)throw Error('guard')
                      }
                    }""")
                    if open_film:
                        # Public Blender open film, title and language only. No provider script.
                        assert not panel.locator("#query").input_value()
                        panel.click("#quick")
                        expect(panel.locator("#query")).to_have_value("Tears of Steel")
                        try:
                            expect(panel.locator("#log")).to_contain_text("Automatically loaded",timeout=48000)
                        except AssertionError:
                            print("Catalog result",panel.locator("#log").text_content()[:140],flush=True)
                            raise
                        expect(panel.locator("#scanState")).to_contain_text("Local check complete",timeout=10000)
                        count=panel.evaluate("cues.length")
                        assert count>0 and not attempts and not panel.evaluate("linked||calls||visible")
                        print("PASS public YouTube movie, detected title, automatic public SRT and local scan",count,"cues",flush=True)
                        panel.click("#stop")
                        assert panel.evaluate("!raw&&!tabSelection&&!cues.length")
                        panel.close()
                        allowed+=1
                        continue
                    if catalog_mode:
                        # Only the public tab label, through the user-activated browser grant.
                        # The page receives no script and the catalog receives no request.
                        title=panel.evaluate("async()=> (await chrome.tabs.get(tabId)).title") or ""
                        panel.uncheck("#auto")
                        panel.click("#tabTitle")
                        panel.wait_for_function("()=>!!tabSelection||$('notice').textContent.includes('No clear movie')",timeout=4000)
                        result=panel.locator("#query").input_value()
                        if result!=expected[brand]:
                            print("UNEXPECTED title",brand,repr(title[:120]),"query",repr(result),flush=True)
                            panel.close()
                            continue
                        print("PASS public title",brand,"query",repr(result) if result else "withheld",flush=True)
                        assert not attempts and not panel.evaluate("linked||calls")
                        panel.close()
                        allowed+=1
                        continue
                    panel.check("#authorized")
                    panel.click("#connect")
                    expect(panel.locator("#notice")).to_contain_text("manual title")
                    assert not panel.evaluate("calls") and not attempts and not panel.evaluate("linked")
                    panel.close()
                    allowed += 1
                    print("PASS",brand,response.status,"public page, activeTab title route, no script or lookup on attach",flush=True)
                finally:
                    page.close()
            print("Verified public pages",allowed,"of",len(pages),flush=True)
            if not catalog_mode:assert allowed==len(pages)
            else:assert allowed>=10, "Public movie or rejection coverage regressed"
        finally:
            ctx.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        for exe in [Path(os.environ['LOCALAPPDATA'])/'ms-playwright/chromium-1248/chrome-win64/chrome.exe',
                    Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')]:
            run(pw,exe)
