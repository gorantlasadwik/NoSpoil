"""Real Companion in an isolated browser. Hosts, player UI and catalog replies are fixtures unless --live is explicit."""
from pathlib import Path
import os, tempfile, zipfile, hashlib, json, sys
from playwright.sync_api import sync_playwright, expect
labels = ["YouTube","JioHotstar","Hotstar","Netflix","Prime Video","Amazon Prime Video","aha","ZEE5","SonyLIV","Amazon MX Player","Sun NXT","hoichoi","ManoramaMAX","ETV Win","Lionsgate Play","discovery+","Apple TV+","HBO Max","Hulu","Tubi","Peacock","Paramount+","Crunchyroll","MUBI","The Roku Channel","Pluto TV","Vimeo","Dailymotion","Twitch","Plex","Disney+","MX Player","Apple TV","JioCinema","Zee 5","Sony LIV","SunNXT","ETVWin","aha Video","Disney+ Hotstar","Jio Hotstar","Max"]
from platform_cases import CASES
labels.extend(["Airtel Xstream Play","Airtel Xstream","Xstream Play"])
domains = {host:brand for host,_,brand,_ in CASES}
owned='owned.example.invalid'
origin='https://'+owned
lab=Path("build/local-checks")
lab.mkdir(exist_ok=True)
addon=Path('build/NoSpoil-companion-local.zip')
def check(pw,exe,name):
 with tempfile.TemporaryDirectory() as d:
    root=Path(d)
    folder=root/'addon'
    digest=hashlib.sha256(addon.read_bytes()).hexdigest()
    with zipfile.ZipFile(addon) as z:z.extractall(folder)
    path=folder/'manifest.json'
    m=json.loads(path.read_bytes())
    assert not m.get("host_permissions") and not m.get("content_scripts")
    # Grant only in a disposable test profile. Intercept every simulated page.
    m['host_permissions']=['https://'+h+'/*' for h in [owned,*domains]]
    path.write_text(json.dumps(m))
    ctx=pw.chromium.launch_persistent_context(root/'profile',headless=True,executable_path=exe,
       args=[f'--disable-extensions-except={folder}',f'--load-extension={folder}','--disable-background-networking','--mute-audio'])
    try:
        video=ctx.pages[0]
        def pageFixture(route):
            route.fulfill(content_type='text/html',body="""<!doctype html><meta charset="utf-8">
<title>Private site label</title>
<script type="application/ld+json">{"@type":"Movie","name":"Fixture Film","datePublished":"2020-01-01"}</script>
<style>body{margin:0;background:#111}section{position:relative;width:800px;height:450px;background:#172537}video{width:100%;height:100%}
footer{position:absolute;inset:auto 0 0;display:flex;height:48px;justify-content:flex-end;align-items:center;background:#080e17}
button{font:600 16px system-ui;border:0;color:white;background:transparent;height:44px;width:50px}input{display:none}</style>
<input type=file><section><video muted></video><footer role="toolbar"><button>CC</button><button aria-label="Settings" id="gear">⚙</button><button>⛶</button></footer></section>""")
        video.route('https://**/*',pageFixture)
        video.goto(origin+'/watch')
        video.set_input_files('input','research/lab/demo.mp4')
        video.evaluate("""async()=>{
         window.v=document.querySelector('video');v.src=URL.createObjectURL(document.querySelector('input').files[0]);
         await new Promise(r=>v.onloadedmetadata=r);v.currentTime=13;await new Promise(r=>v.onseeked=r)
        }""")
        client=ctx.new_page()
        client.set_default_timeout(6500)
        video.set_default_timeout(6500)
        calls=[];errors=[]
        client.on("pageerror",lambda e:errors.append(str(e)))
        key=hashlib.sha256(str(folder).encode('utf-16le')).hexdigest()[:32]
        base='chrome-extension://'+''.join(chr(97+int(c,16)) for c in key)+'/companion.html'
        client.goto(base)
        tid=client.evaluate("async()=> (await chrome.tabs.query({})).find(t=>!t.active).id")
        client.goto(base+'?tab='+str(tid))
        L=client.locator
        def answer(route):
            url=route.request.url
            calls.append(url)
            if '/v1/by-title' in url:
                return route.fulfill(json=dict(title=dict(name='Fixture Film',year=2020),
                  subtitles=dict(items=[dict(language='en',format='srt',bytes=100,cues=1,
                  duration_s=video_duration,download_url='https://api.thesubtitledb.org/get/good3')])))
            if '/get/good3' in url:
                end=int(video_duration)
                return route.fulfill(body=f'1\n00:00:01,000 --> 00:{end//60:02}:{end%60:02},000\nFirst line.\n')
            return route.fulfill(status=503,body='unavailable')
        video_duration=video.evaluate("v.duration")
        client.route("https://**/*",answer)
        for label in labels:
            result=client.evaluate("label=>[movieTitle('Fixture Film (2020) | '+label),movieTitle(label)]",label)
            assert result==['Fixture Film 2020',''],(label,result)
        for s,t in [('దేశం – Season 2 Episode 3: Title','దేశం S02E03'),('Private@example.com',''),('https://wrong',''),
                    ('JioHotstar | Home',''),('Test S02E14 - ZEE5','Test S02E14'),('Example | Cast | @channel - YouTube','Example'),
                    ('Prime Video: Show Season 2',''),('Watch Fixture Film Online | aha','Fixture Film'),
                    ('దేశం సీజన్ ౨ Episode ౩','దేశం S02E03'),('దేశం Season 2 ఎపిసోడ్ ౩','దేశం S02E03'),
                    ('कथा सीज़न २ एपिसोड ३','कथा S02E03'),('কথা সিজন ২ পর্ব ৩','কথা S02E03'),
                    ('عرض الموسم ٢ الحلقة ٣','عرض S02E03'),('故事第２季第３集','故事 S02E03'),
                    ('Façade Saison 2 Épisode 3','Façade S02E03'),('Mundo Temporada 2 Episódio 3','Mundo S02E03'),
                    ('Serie Staffel 2 Folge 3','Serie S02E03'),('극 시즌 2 에피소드 3','극 S02E03')]:
            value=client.evaluate('s=>movieTitle(s)',s)
            assert value==t,(s,t,value)
        print('PASS',name,ctx.browser.version,len(labels),'service labels, 10 localized episode cases, generic labels and URL/email refusals',flush=True)
        client.check('#authorized');client.check('#inlineBar');client.check('#auto')
        client.click('#connect')
        expect(L('#query')).to_have_value('Fixture Film 2020')
        expect(L('#log')).to_contain_text('Automatically loaded')
        assert calls and all('Private' not in u and owned not in u for u in calls)
        assert any('q=Fixture+Film' in u and '2020' not in u for u in calls)
        gear=video.locator('#gear')
        dock=video.locator('footer > span')
        expect(dock).to_have_count(1)
        assert gear.evaluate("g=>g.previousElementSibling.tagName==='SPAN'")
        def tap():
            b=dock.bounding_box()
            video.mouse.click(b['x']+b['width']/2,b['y']+b['height']/2)
        tap()
        video.wait_for_timeout(220)
        bar=video.locator("html > div").last
        assert bar.count()
        # Click via trusted mouse input into the closed component.
        def click_button(label):
            obj=video.get_by_role("button",name=label,exact=True)
            if obj.count():obj.click()
            else:
                b=dock.bounding_box()
                video.mouse.click(b['x']-117,b['y']-30)
        click_button('Show NoSpoil captions')
        expect(L('#caption')).to_have_text('First line.')
        video.wait_for_timeout(280)
        video.screenshot(path=lab/(name+'-player.png'),clip=dict(x=0,y=0,width=800,height=450))
        b=dock.bounding_box()
        video.mouse.click(b['x']-45,b['y']-30)
        expect(L('#offset')).to_have_value('-500')
        video.mouse.click(b['x']-4,b['y']-30)
        expect(L('#offset')).to_have_value('0')
        video.evaluate("window.nt=v.addTextTrack('subtitles','Original','en');nt.mode='showing'")
        expect(L('#show')).to_be_disabled()
        expect(L('#caption')).to_be_empty()
        video.evaluate("nt.mode='disabled'")
        expect(L('#caption')).to_have_text('First line.')
        for label in ['సెట్టింగ్‌లు','அமைப்புகள்','ಸೆಟ್ಟಿಂಗ್‌ಗಳು','ക്രമീകരണങ്ങൾ','সেটিংস','الإعدادات','Cài đặt','設定','Settings · 1080p HD (s)','Ajustes - HD','تنظیمات','הגדרות','Налаштування','Ρυθμίσεις','Inställningar','Indstillinger','Innstillinger','Asetukset','Nastavení','Beállítások','Tetapan','सेटिङहरू']:
            video.evaluate("""label=>{
               const g=document.querySelector('#gear'),b=g.cloneNode(true);
               b.setAttribute('aria-label',label);g.replaceWith(b)
            }""",label)
            expect(dock).to_have_count(1)
            assert gear.evaluate("b=>b.previousElementSibling.tagName==='SPAN'")
            video.wait_for_timeout(180)
            expect(dock).to_have_count(1)
        print('PASS replacement Settings buttons in 22 localized and decorated labels',flush=True)
        video.keyboard.press('Escape')
        # A virtual DOM can reuse the old node for a different command.
        # Attribute and label changes must invalidate a cached anchor.
        for label in ["Settings", "సెట్టింగ్స్","Configuración","Player Settings · HD"]:
            video.evaluate("""label=>{
              const old=document.getElementById("gear");
              old.id="audio";old.setAttribute("aria-label","Audio");
              const next=document.createElement("button");
              next.id="gear";next.setAttribute("aria-label",label);next.textContent="⚙";
              old.parentElement.append(next)
            }""",label)
            expect(video.locator('footer > span:has(+ #gear)')).to_have_count(1,timeout=520)
            video.evaluate('document.getElementById("audio").remove()')
            expect(dock).to_have_count(1)
        video.evaluate("""()=>{
          const gear=document.getElementById('gear');
          const other=gear.cloneNode(true);other.id="other";gear.after(other)
        }""")
        expect(dock).to_have_count(0,timeout=520)
        video.evaluate('document.getElementById("other").remove()')
        expect(dock).to_have_count(1,timeout=520)
        video.evaluate("""()=>{
          const bar=document.querySelector("footer");
          const newBar=bar.cloneNode(true);newBar.querySelector("span").remove();bar.replaceWith(newBar)
        }""")
        expect(video.locator('footer > span:has(+ #gear)')).to_have_count(1,timeout=520)
        print('PASS live gear reassignment, ambiguity refusal and full toolbar replacement',flush=True)
        # An owner-reserved slot projected beside the real gear in a closed
        # component. Read geometry only via the fixture's public callbacks.
        video.evaluate("""()=>{
          v.id='feature-film';
          const gear=document.querySelector('#gear'),holder=document.createElement('owner-controls');
          window.savedGear=gear;gear.replaceWith(holder);
          const root=holder.attachShadow({mode:'closed'});
          root.innerHTML='<div style="display:flex"><slot name="tools"></slot><button aria-label="Settings" style="height:44px;width:50px;background:transparent;color:white;font:23px system-ui;border:none">⚙</button></div>';
          const gearButton=root.querySelector('button');
          window.gearBox=()=>gearButton.getBoundingClientRect().toJSON();
          window.gearClicks=0;gearButton.onclick=()=>gearClicks++;
          holder.innerHTML='<span slot="tools" style="display:flex;width:44px;height:44px" data-nosp-slot-for="feature-film"></span>'
        }""")
        reserved=video.locator('owner-controls [slot=tools] > span')
        expect(reserved).to_have_count(1)
        rect=reserved.bounding_box()
        native=video.evaluate('gearBox()')
        assert abs(rect['x']+rect['width']-native['x'])<1 and abs(rect['y']-native['y'])<1
        video.mouse.click(native['x']+22,native['y']+22)
        assert video.evaluate('gearClicks===1')
        video.mouse.click(rect['x']+22,rect['y']+22)
        video.wait_for_timeout(250)
        video.screenshot(path=lab/(name+'-owner-slot.png'),clip=dict(x=0,y=0,width=800,height=450))
        video.mouse.click(rect['x']-66,rect['y']-30)
        expect(L('#offset')).to_have_value('-500')
        video.mouse.click(rect['x']-21,rect['y']-30)
        expect(L('#offset')).to_have_value('0')
        video.keyboard.press('Escape')
        holder=video.locator('owner-controls [slot=tools]')
        holder.evaluate("e=>e.dataset.nospSlotFor='another-film'")
        expect(reserved).to_have_count(0)
        holder.evaluate("e=>{e.textContent='CC';e.dataset.nospSlotFor='feature-film'}")
        video.wait_for_timeout(1000)
        expect(reserved).to_have_count(0)
        expect(holder).to_have_text('CC')
        holder.evaluate("e=>{e.textContent='';e.replaceWith(e.cloneNode(false))}")
        expect(reserved).to_have_count(1)
        holder.evaluate("e=>e.removeAttribute('data-nosp-slot-for')")
        expect(reserved).to_have_count(0)
        video.evaluate("document.querySelector('owner-controls').replaceWith(savedGear);v.removeAttribute('id')")
        expect(dock).to_have_count(1)
        assert video.evaluate("v.paused&&v.currentTime===13")
        print('PASS owner slot in closed toolbar, adjacent original Settings, offset, mismatch, occupied, remount and revoke',flush=True)
        video.evaluate("""()=>{
          const gear=document.querySelector('#gear'),holder=document.createElement('player-controls');
          window.savedGear=gear;gear.replaceWith(holder);
          const root=holder.attachShadow({mode:'open'});
          root.innerHTML='<div style="display:flex"><button style="width:48px;height:44px" data-nosp-settings id="gear">HD</button></div>';
          window.gearClicks=0;root.querySelector('button').onclick=()=>gearClicks++;
          // A second Settings button outside the lower toolbar must not interfere.
          const account=document.createElement('button');account.title='Settings';account.id='account';
          account.style.cssText='position:absolute;top:10px;right:30px';holder.closest('section').append(account)
        }""")
        inside=video.locator('player-controls span:has(+ #gear)')
        expect(inside).to_have_count(1)
        video.bring_to_front()
        video.locator('player-controls #gear').click()
        assert video.evaluate('gearClicks===1')
        video.evaluate("document.querySelector('section').requestFullscreen()")
        video.wait_for_timeout(1050)
        expect(inside).to_have_count(1)
        video.evaluate('document.exitFullscreen()')
        video.evaluate("document.querySelector('player-controls').replaceWith(savedGear);document.querySelector('#account').remove()")
        expect(inside).to_have_count(0)
        print('PASS owner-declared settings, separate open shadow toolbar, secondary header ignored, fullscreen, original gear works',flush=True)
        video.wait_for_timeout(500)
        expect(dock).to_have_count(1)
        video.keyboard.press('Alt+o')
        expect(L('#caption')).to_have_text('')
        video.evaluate("""document.querySelector('script').textContent=JSON.stringify({'@type':'TVEpisode',partOfSeries:{name:'Fixture Film'},partOfSeason:{seasonNumber:1},episodeNumber:4})""")
        expect(L('#query')).to_have_value('')
        expect(dock).to_have_count(0)
        assert video.evaluate("v.paused&&v.currentTime===13")
        calls.clear()
        client.check('#authorized');client.check('#auto');client.click('#connect')
        expect(L('#query')).to_have_value('Fixture Film S01E04')
        expect(L('#log')).to_contain_text('Automatically loaded')
        assert any('/season/1/episode/4?' in u for u in calls)
        client.click('#stop')
        print('PASS settings neighbor, trusted toggle, seek clock untouched, toolbar replacement, metadata change, episode URL',flush=True)
        calls.clear()
        video.evaluate("""document.querySelector('script').textContent=JSON.stringify([
          {'@type':'Movie',name:'First'}, {'@type':'Movie',name:'Second'}])""")
        client.check('#authorized');client.check('#auto');client.click('#connect')
        expect(L('#log')).to_contain_text('ambiguous')
        assert not calls
        client.click('#stop')
        video.evaluate("""document.querySelector('script').remove();
          const description=document.createElement('meta');description.name='description';
          description.content='Watch "Blade Runner 2049" on this page.';document.head.append(description)""")
        client.check('#authorized');client.check('#auto');client.click('#connect')
        expect(L('#query')).to_have_value('Blade Runner 2049')
        expect(L('#log')).to_contain_text('No verified automatic match')
        assert any('q=Blade+Runner+2049' in u for u in calls)
        assert all('this+page' not in u for u in calls)
        client.click('#stop')
        print("PASS ambiguity abstention, quoted description, year in movie name retained, no description shared",flush=True)
        for host,path,label,_ in CASES:
            video.goto('https://'+host+path)
            video.evaluate('label=>document.title="Fixture Film (2020) | "+label',label)
            video.wait_for_timeout(200)
            calls.clear()
            client.click('#tabTitle')
            expect(L('#query')).to_have_value('Fixture Film 2020')
            assert not calls
            client.check('#auto')
            expect(L('#log')).to_contain_text('Automatically loaded')
            assert not video.locator('footer > span').count()
            assert all(host not in url and 'Private' not in url for url in calls)
            video.evaluate('document.title="Another Film"')
            expect(L('#query')).to_have_value('')
            expect(L('#save')).to_be_disabled()
            print('PASS intercepted title only',host,'no typing or player attachment, clear on tab change',flush=True)
        client.click('#float')
        client.wait_for_timeout(600)
        available=client.evaluate("!!floating && !floating.closed")
        print("Floating controls",available,L('#notice').text_content(),flush=True)
        assert available
        assert client.evaluate("floating.document.querySelector('#play').click();!!base")
        client.click('#stop')
        assert client.evaluate("!floating")
        if '--live' in sys.argv:
            client.unroute('https://**/*',answer)
            video.goto(origin+'/public-fixture')
            video.evaluate('document.title="Sintel (2010)"')
            video.wait_for_timeout(250)
            client.check('#auto')
            client.click('#tabTitle')
            expect(L('#query')).to_have_value('Sintel 2010')
            expect(L('#log')).to_contain_text('Automatically loaded',timeout=48000)
            expect(L('#info')).to_contain_text('cues')
            print("PASS real catalog, no typing, Wasm parse",L('#log').text_content()[:58],L('#info').text_content(),flush=True)
            client.click('#stop')
        assert not errors,errors
        assert hashlib.sha256(addon.read_bytes()).hexdigest()==digest
        print("PASS local candidate",digest,flush=True)
    finally:
        ctx.close()
with sync_playwright() as pw:
    check(pw,Path(os.environ['LOCALAPPDATA'])/'ms-playwright/chromium-1248/chrome-win64/chrome.exe','chromium')
    check(pw,Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),'edge')
