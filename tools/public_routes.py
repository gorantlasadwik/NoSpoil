"""Signed-out, public service pages. Test the actual toolbar grant without player access."""
import hashlib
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
                    panel.route("https://**/*",lambda r: (attempts.append(1),r.abort()))
                    # Guard only extension APIs. No scripts or DOM reads on service origins.
                    panel.evaluate("""()=>{
                      window.calls=0;
                      for(const [obj,key] of [[chrome.scripting,'executeScript'],[chrome.runtime,'sendNativeMessage']]){
                        const deny=()=>{calls++;throw Error('denied')};
                        obj[key]=deny;if(obj[key]!==deny)throw Error('guard')
                      }
                    }""")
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
            assert allowed==len(pages)
        finally:
            ctx.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        for exe in [Path(os.environ['LOCALAPPDATA'])/'ms-playwright/chromium-1248/chrome-win64/chrome.exe',
                    Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')]:
            run(pw,exe)
