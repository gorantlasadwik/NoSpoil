"""Signed-out, local adapter checks on two informational NASA examples.
No account actions, network inspection, media downloads or caption/audio logs.
Runs from the unpacked Windows Sync bundle without persistent registration.
"""
from pathlib import Path
import sys,hashlib,json,subprocess
import clock_public as public
from playwright.sync_api import sync_playwright, expect

cases={"watch":"https://www.youtube.com/watch?v=qwL3u2PcwuA","short":"https://www.youtube.com/shorts/dQ9NDe3BaEk"}
results=[]
def observe(ctx,cdp,kind,url):
    page=ctx.new_page()
    page.add_init_script("""{
      window.nsAdCount=0;
      let active=false;
      new MutationObserver(()=>{
        const now=!!document.querySelector('#movie_player.ad-showing,#movie_player.ad-interrupting');
        if(now&&!active)window.nsAdCount++;
        active=now;
      }).observe(document,{childList:true,subtree:true,attributes:true,attributeFilter:['class']})
    }""")
    page.set_default_timeout(4500)
    panel=None
    result={"kind":kind,"url":url}
    results.append(result)
    try:
        page.goto(url,wait_until="domcontentloaded",timeout=35000)
        page.wait_for_timeout(4300)
        assert page.url.split('?')[0]==url.split('?')[0] and (kind=="short" or page.url.split('&')[0]==url)
        page.mouse.move(450,330)
        video=page.locator("video:visible").first
        video.wait_for(state="visible",timeout=15000)
        def content():
            page.wait_for_function("()=>!document.querySelector('.ad-showing,.ad-interrupting')",timeout=120000)
        content()
        prefill=None
        if "--early" in sys.argv or "--startup" in sys.argv:
            content()
            prefill=ctx.new_cdp_session(page)
            prefill.send("Network.enable")
            prefill.send("Network.emulateNetworkConditions",dict(offline=False,latency=30,downloadThroughput=32000 if '--startup' in sys.argv else 80000,uploadThroughput=-1))
        if video.evaluate("v=>v.paused"):
            page.keyboard.press("k")
        page.wait_for_timeout(1500)
        if video.evaluate("v=>v.paused"):
            ax=ctx.new_cdp_session(page)
            public.playback_button(ax,page)
            ax.detach()
            page.wait_for_timeout(1200)
            if video.evaluate("v=>v.paused"):video.click(timeout=7000)
        page.wait_for_function("()=>[...document.querySelectorAll('video')].some(v=>v.clientWidth&&v.currentTime>0&&!v.paused&&!v.mediaKeys)&&!document.querySelector('.ad-showing,.ad-interrupting')",timeout=22000)
        author=page.locator('a[href="/@NASA" i]').first
        assert "NASA" in author.get_attribute("href",timeout=5000).upper()
        assert page.url.split("?")[0]==url.split("?")[0] and (kind=="short" or page.url.split("&")[0]==url)
        panel=public.activate(ctx,cdp,page)
        panel.on("pageerror",lambda e:print("Panel error",e.name))
        btn=page.locator('button[aria-label="NoSpoil captions"]')
        assert btn.count()==0
        panel.click("#ytTools summary")
        panel.check("#ytGrant")
        switch=kind=="short" and "--switch" in sys.argv
        if kind=="watch" or switch:panel.check("#ytTranscript")
        panel.check("#ytAudio")
        panel.evaluate("""()=>{window.stats={samples:0,audible:0,speech:0,lines:0,tracks:0,flags:0};const orig=ytUpdate;
        ytUpdate=(r,m)=>{
         if(m.kind==='time'&&Number.isFinite(m.level)){stats.samples++;if(m.level>-60)stats.audible++}
         if(m.kind==='line'&&m.line)stats.lines++;
         if(m.kind==='track')stats.tracks++;
         if(m.kind==='speech')stats.speech++;
         if(m.kind==='wait'){
          stats.waits??={};stats.waits[m.reason]=(stats.waits[m.reason]||0)+1
         }
         orig(r,m);
         if($('ytFinding').textContent)stats.flags++
        }}""")
        def stress():
            # Throttle only the disposable video tab, then restore bandwidth.
            content()
            session=prefill or ctx.new_cdp_session(page)
            if not prefill:session.send("Network.enable")
            limit=16384 if "--slow" in sys.argv else 1024
            result["bytesPerSecond"]=limit
            def offline(enabled):
                session.send("Network.emulateNetworkConditions",dict(offline=False,latency=100 if enabled else 0,downloadThroughput=limit if enabled else -1,uploadThroughput=-1))
            try:
                offline(True)
                # Seek just beyond the current buffered range on the real player.
                edge=video.evaluate("v=>v.buffered.length?v.buffered.end(v.buffered.length-1):0")
                total=video.evaluate("v=>v.duration")
                result["duration"]=round(total,2)
                result["bufferEnd"]=round(edge,2)
                key=min(8,max(3,int(edge*10/total)+1))
                if "--early" in sys.argv or "--startup" in sys.argv:
                    # Exercise the first minute independently of later CDN errors.
                    if "--startup" in sys.argv:
                        key=max(1,int(edge*10/total)+1)
                    key=min(key,int(55*10/total))
                    assert 1<=key<=9 and total*key/10>video.evaluate("v=>v.currentTime")
                if "--drain" in sys.argv:
                    for _ in range(4):page.keyboard.press("Shift+Period")
                    page.wait_for_function("""()=>{
                      const v=document.querySelector('#movie_player video');
                      return v.ended||v.currentTime>=v.duration-1||v.readyState<3
                    }""",timeout=90000)
                    result["endOfMedia"]=video.evaluate("v=>v.ended||v.currentTime>=v.duration-1")
                    assert not result["endOfMedia"], "No buffer starvation before end of media"
                    page.wait_for_timeout(600)
                else:
                    if "--startup" in sys.argv:
                        # Use the standard HTML media seek on the authorized test clip.
                        assert not video.evaluate("v=>!!v.mediaKeys||!!v.closest('.ad-showing,.ad-interrupting')")
                        video.evaluate("(v,t)=>v.currentTime=t",total*key/10)
                    else:page.keyboard.press(str(key))
                    if "--extended" in sys.argv:
                        panel.wait_for_function("()=>!remote?.sample&&$('state').textContent.includes('Waiting for YouTube')",timeout=30000)
                        page.wait_for_timeout(1300)
                        result["longHold"]=panel.evaluate("!remote.sample&&!remote.local&&$('state').textContent.includes('Waiting for YouTube')")
                        assert result["longHold"]
                    else:page.wait_for_timeout(2300)
                result["buffered"]=video.evaluate("v=>v.seeking||v.readyState<3")
                result["held"]=panel.evaluate("!remote?.sample&&!$('caption').textContent")
            finally:
                resumeAt=video.evaluate("v=>v.currentTime")
                offline(False)
                session.detach()
            content()
            result["resumeAt"]=round(resumeAt,2)
            try:
                page.wait_for_function("t=>{const v=document.querySelector('#movie_player video');return v&&!v.paused&&!v.seeking&&v.readyState>=3&&v.currentTime>t+.35}",arg=resumeAt,timeout=45000)
                panel.wait_for_function("t=>remote?.sample?.state==='playing'&&clock>t",arg=resumeAt,timeout=5000)
                result["directResume"]=True
            except Exception:
                result["directResume"]=False
                result["playerWaiting"]=video.evaluate("v=>v.seeking||v.readyState<3")
                result["playerErrorVisible"]=page.locator(".ytp-error:visible,.ytp-error-content-wrap:visible").count()>0
                result["stall"]=video.evaluate("v=>({at:v.currentTime,ended:v.ended,paused:v.paused,seeking:v.seeking,ready:v.readyState,error:v.error?.code})")
                raise
            result["difference"]=round(abs(panel.evaluate("clock")-video.evaluate("v=>v.currentTime")),2)
            result["recovered"]=result["difference"]<.75
        panel.click("#ytStart")
        if "--startup" in sys.argv:
            panel.wait_for_function("()=>remote?.sample?.state==='playing'",timeout=12000)
            page.bring_to_front()
            page.mouse.move(500,360)
            # Give the player keyboard focus without toggling playback.
            video.evaluate("v=>v.focus()")
            stress()
        if switch:
            page.wait_for_url("**/watch?v="+url.split("/")[-1]+"*",timeout=50000)
            result["switched"]=page.url.split("&")[0]=="https://www.youtube.com/watch?v="+url.split("/")[-1]
            video.wait_for(state="visible",timeout=12000)
            if video.evaluate("v=>v.paused"):page.keyboard.press("k")
            expect(btn).to_be_visible(timeout=16000)
        page.wait_for_timeout(1700)
        page.bring_to_front()
        page.mouse.move(512,355)
        page.wait_for_timeout(400)
        result["buttons"]=btn.count()
        if btn.count():
            result["gear"]=btn.evaluate("b=>b.nextElementSibling?.matches('.ytp-settings-button,button[aria-label=Settings]')||false")
            result["rect"]=btn.evaluate("b=>[b.clientWidth,b.clientHeight]")
        result["layout"]=page.evaluate("""()=>({active:document.querySelectorAll('ytd-reel-video-renderer[is-active]').length,
         settings:[...document.querySelectorAll('[aria-label="Settings"],.ytp-settings-button')].slice(0,4).map(b=>[b.tagName,b.className.slice(0,80),b.clientWidth]),
         videos:[...document.querySelectorAll('video')].filter(v=>v.clientWidth).map(v=>[v.closest('ytd-reel-video-renderer')?.hasAttribute('is-active'),v.closest('.html5-video-player')?.id,v.paused,v.muted,v.currentSrc.startsWith('blob:')])})""")
        result["anchor"]=btn.evaluate("b=>b.nextElementSibling?.querySelector('button')?.ariaLabel") if btn.count() else None
        cc=page.locator('.ytp-subtitles-button:visible').first
        result["cc"]=cc.get_attribute("aria-label") if cc.count() else None
        if cc.count() and cc.get_attribute('aria-pressed')=='false':
            try:cc.click(timeout=1400)
            except Exception:page.keyboard.press("c")
        elif not cc.count():
            more=page.locator("ytd-reel-video-renderer button[aria-label='More actions']:visible").first
            if more.count():
                more.click(timeout=2400)
                page.wait_for_timeout(500)
                choices=page.locator("[role=menuitem]:visible, ytd-menu-service-item-renderer:visible, yt-list-item-view-model:visible")
                result["menu"]=[n[:48] for n in choices.all_inner_texts()[:8]]
                option=choices.filter(has_text="Captions").first
                if option.count():
                    option.click(timeout=2000)
                    page.wait_for_timeout(350)
                    result["options"]=[n[:48] for n in choices.all_inner_texts()[:6]]
                    english=choices.filter(has_text="English").first
                    if english.count():english.click(timeout=2000)
                else:page.keyboard.press("Escape")
            else:page.keyboard.press("c")
        page.wait_for_timeout(5200)
        result["rendered"]=page.evaluate("""()=>[...document.querySelectorAll('[class*="caption" i], [id*="caption" i]')].filter(n=>n.getClientRects().length&&typeof n.className==='string'&&n.className.length<110).map(n=>[n.className,n.innerText?.length]).slice(-8)""")
        result["ccAfter"]=page.evaluate("""()=>[...document.querySelectorAll('.ytp-subtitles-button')].map(b=>[b.ariaLabel,b.ariaPressed,b.getAttribute('aria-disabled')])""")
        if not panel.evaluate('stats.lines||stats.tracks'):
            page.keyboard.press('Escape')
            page.keyboard.press('c')
            page.wait_for_timeout(1300)
            if page.locator('.ytp-subtitles-button[aria-pressed="false"]').count():page.keyboard.press('c')
            page.wait_for_timeout(3000)
        if btn.count():
            video.scroll_into_view_if_needed()
            page.mouse.move(512,396)
            if kind=="watch" and not panel.evaluate("!!raw||!!remote?.hasCC"):
                try:
                    more=page.locator("ytd-watch-metadata #expand:visible").first
                    if more.count():more.click(timeout=1500)
                    show=page.get_by_role("button",name="Show transcript",exact=True).first
                    if show.count():show.click(timeout=1800)
                    panel.wait_for_function("()=>!!raw",timeout=4500)
                    result["manualTranscript"]=True
                except Exception:pass
                video.scroll_into_view_if_needed()
                page.mouse.move(512,390)
            if not panel.evaluate("!!raw||!!remote?.hasCC"):
                panel.set_input_files("#file",dict(name="marker.srt",mimeType="text/plain",buffer=b"1\n00:00:00,000 --> 00:00:01,000\nWho is the killer?\n\n2\n00:00:01,000 --> 00:00:28,000\nIt was my father.\n"))
                panel.wait_for_function("()=>!!raw")
                result["marker"]=True
            page.wait_for_timeout(380)
            init=btn.get_attribute("aria-pressed")
            btn.click(timeout=2800)
            page.wait_for_timeout(450)
            result["toggle"]=init!=btn.get_attribute("aria-pressed")
            if result["toggle"]:btn.click(timeout=2100)
        page.wait_for_timeout(4100)
        if "--regular" in sys.argv:
            page.bring_to_front()
            video.scroll_into_view_if_needed()
            page.mouse.move(540,335)
            page.locator(".ytp-fullscreen-button:visible").first.click()
            page.wait_for_function("()=>!!document.fullscreenElement",timeout=5000)
            page.mouse.move(510,332)
            expect(btn).to_be_visible()
            result["fullscreen"]=btn.evaluate("b=>document.fullscreenElement.contains(b)&&b.nextElementSibling.matches('.ytp-settings-button')")
            page.keyboard.press("f")
            page.wait_for_function("()=>!document.fullscreenElement")
            result["beforeSeekCues"]=panel.evaluate("cues.length")
            if "--startup" not in sys.argv:stress()
        result["clock"]=panel.evaluate("!!remote?.youtube&&clock>0&&!!remote.sample")
        result["imported"]=panel.evaluate("!window.stats.tracks?0:cues.length")
        result["transcriptRows"]=page.locator("ytd-transcript-segment-renderer,yt-transcript-segment-view-model,transcript-segment-view-model").count()
        result["audio"]=panel.locator("#ytStatus").text_content()[:100]
        panel.click("#stop",timeout=2400)
        expect(btn).to_have_count(0,timeout=3500)
        result["removed"]=True
    except Exception as e:
        result["failure"]=type(e).__name__
        import traceback
        result["line"]=next((t.lineno for t in traceback.extract_tb(e.__traceback__) if t.name=='observe'),0)
    finally:
        if panel and not panel.is_closed():
            result["signals"]=panel.evaluate("window.stats")
            result["state"]=panel.locator("#state").text_content()[:40]
            result["alert"]=panel.locator("#ytStatus").text_content()[:100]
            panel.close()
        if not page.is_closed():result["adBreaks"]=page.evaluate("window.nsAdCount||0")
        page.close()
    return result

def run(engine):
    bundle=Path("build/NoSpoil-sync-local.zip")
    print("Bundle",hashlib.sha256(bundle.read_bytes()).hexdigest())
    public.clean()
    subprocess.run([str(public.setup),"--install"],check=True)
    try:
        public.pages["YouTube"]=cases["watch"]
        def hook(ctx,cdp,name,url):
            if "demo" in name:return "public NASA adapter checks"
            kind="short" if "zoo" in name else "watch"
            if "--short-watch" in sys.argv:
                if kind=="short":return "skipped"
                return observe(ctx,cdp,"watch","https://www.youtube.com/watch?v="+cases["short"].split("/")[-1])
            if "--regular" in sys.argv and kind=="short":return "skipped"
            if "--only-short" in sys.argv and kind=="watch":return "skipped"
            return observe(ctx,cdp,kind,cases[kind])
        public.inspect=hook
        with sync_playwright() as pw:public.run(pw,engine)

    finally:
        subprocess.run([str(public.setup),"--remove"],check=True)
        public.clean()
if __name__=="__main__":
    if "--long" in sys.argv:cases["watch"]="https://www.youtube.com/watch?v=4czjS9h4Fpg"
    if "--second" in sys.argv:cases["watch"]="https://www.youtube.com/watch?v=rM0njdphTL8"
    run("edge" if "--edge" in sys.argv else "chromium")
    assert results and all(r.get('clock') and r.get('buttons')==1 and (r.get('gear') or r.get("anchor")=="More actions") and r.get('toggle') and r.get('removed')
        and r['signals']['audible'] and r['signals']['speech'] and (not r.get("marker") or r["signals"]["flags"]) for r in results)
    for row in results:
        if "--regular" in sys.argv:assert row["fullscreen"] and row["directResume"] and row["recovered"] and (not row["buffered"] or row["held"])
        if "--drain" in sys.argv or "--extended" in sys.argv:assert row["buffered"] and row["held"]
        print(row["kind"],"transcript" if row["imported"] else "visible CC" if row["signals"]["lines"] else "No YouTube CC observed")
        if row["kind"]=="watch" or row.get("switched"):assert row["imported"]>0 or row["signals"]["lines"]>0
