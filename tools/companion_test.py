"""Real extension documents. Isolated grant for owned player only, no user profile or external site scripting."""
from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import tempfile,os,sys,zipfile,hashlib,json
browser=Path(os.environ['LOCALAPPDATA'])/'ms-playwright/chromium-1248/chrome-win64/chrome.exe'
if 'msedge' in sys.argv:browser=Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
def exercise(p,grant):
 with tempfile.TemporaryDirectory() as temp:
    root=Path(temp)
    folder=root/'addon'
    with zipfile.ZipFile('build/NoSpoil-companion-local.zip' if '--local' in sys.argv else 'build/NoSpoil-companion-0.8.1.zip') as z:z.extractall(folder)
    manifest=folder/'manifest.json'
    m=json.loads(manifest.read_bytes())
    assert not m.get('host_permissions') and not m.get('content_scripts')
    if '--archive-grant' in sys.argv:
        m['host_permissions']=m.pop('optional_host_permissions')
        manifest.write_text(json.dumps(m))
    if grant:
        m['host_permissions']=['https://owned.example.invalid/*']
        manifest.write_text(json.dumps(m))
    ctx=p.chromium.launch_persistent_context(root/'profile',executable_path=browser,headless=True,
       args=[f'--disable-extensions-except={folder}',f'--load-extension={folder}','--disable-background-networking','--mute-audio'])
    try:
        video=ctx.pages[0]
        video.route('https://owned.example.invalid/**',lambda r:r.fulfill(content_type='text/html',body='<title>Private episode</title><input type=file><video muted controls></video>'))
        video.goto('https://owned.example.invalid/watch')
        video.set_input_files('input','research/lab/demo.mp4')
        video.evaluate("""async()=>{
            window.v=document.querySelector('video');
            v.src=URL.createObjectURL(document.querySelector('input').files[0]);
            await new Promise(r=>v.onloadedmetadata=r);
            v.currentTime=13;await new Promise(r=>v.onseeked=r)
        }""")
        page=ctx.new_page()
        page.set_default_timeout(8000)
        errors=[];requests=[]
        if '--live' in sys.argv:
            page.on('requestfailed',lambda req:print('request failed',req.failure,flush=True))
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:requests.append(r.url) if r.url.startswith('http') else None)
        key=hashlib.sha256(str(folder).encode('utf-16le')).hexdigest()[:32]
        base='chrome-extension://'+''.join(chr(97+int(c,16)) for c in key)+'/companion.html'
        page.goto(base)
        tid=page.evaluate("async()=> (await chrome.tabs.query({})).find(t=>!t.active).id")
        page.goto(base+'?tab='+str(tid))
        L=page.locator
        page.click('#connect');expect(L('#notice')).to_contain_text('Confirm')
        page.check('#authorized');page.click('#connect')
        if not grant:
            expect(L('#notice')).to_contain_text('manual title')
            page.fill('#start','13')
            page.set_input_files('#file','fixtures/expected.srt')
            expect(L('#info')).to_contain_text('2 cues')
            expect(L('#caption')).to_be_empty()
            page.click('#show');expect(L('#caption')).to_contain_text('witness')
            page.fill('#start','15.1');expect(L('#caption')).to_contain_text('sister')
            page.keyboard.press('Alt+o');expect(L('#caption')).to_be_empty()
            if '--live' not in sys.argv:
                def load_bytes(data):
                    page.set_input_files('#file',dict(name='test.srt',mimeType='text/plain',buffer=data))
                def saved(selector):
                    with page.expect_download() as evt:page.click(selector)
                    return evt.value.path().read_bytes()
                bad_arrow=b'1\n00:00:01,000 -> 00:00:04,000\nCaf\xc3\xa9\n'
                load_bytes(bad_arrow)
                expect(L('#info')).to_contain_text('Standardized')
                assert saved('#save')==bad_arrow
                assert saved('#saveCopy')==bad_arrow.replace(b'->',b'-->')
                doubled='00:00:01,000 --> 00:00:03\n\n测试\n\n\n\n2\n\n00:00:04,000 --> 00:00:06,000\n\n你好\n\n'
                load_bytes(doubled.encode())
                expect(L('#info')).to_contain_text('2 cues')
                expect(L('#info')).to_contain_text('Standardized')
                assert saved('#save')==doubled.encode()
                expected=b'1\n00:00:01,000 --> 00:00:04,000\nCaf\xc3\xa9\n'
                legacy=expected.decode().encode("cp1252")
                load_bytes(legacy)
                expect(L('#info')).to_contain_text('fallback encoding')
                expect(L('#save')).to_be_disabled()
                page.get_by_text('File encoding and compatibility',exact=True).click()
                page.select_option('#fallback','windows-1252')
                load_bytes(legacy)
                expect(L('#info')).to_contain_text('Converted')
                assert saved('#save')==legacy and saved('#saveCopy')==expected
                page.evaluate('bytes=>loadText(Uint8Array.from(bytes),null,true)',list(legacy))
                expect(L('#save')).to_be_disabled()
                expect(L('#info')).to_contain_text('fallback encoding')
                load_bytes(expected.decode().encode('utf-16'))
                expect(L('#info')).to_contain_text('Converted')
                assert saved('#save')==expected.decode().encode('utf-16')
                for invalid in [b'1\n00:00:01 -> 00:00:01\nBad',b'WEBVTT\n\n00:00:00 -> 00:00:03\nBad',b'1\n00:01:00 -> 00:02:00\nBad\n\n2\n00:00:01 -> 00:00:03\nOrder',b'1\n00:00:01 -> 00:00:03\nBad\n2\n00:00:03 -> 00:00:05\nMissing line']:
                    load_bytes(invalid)
                    expect(L('#info')).to_contain_text('No usable')
                    expect(L('#save')).to_be_disabled()
                    expect(L('#saveCopy')).to_be_hidden()
                    expect(L('#show')).to_be_disabled()
                print("PASS compatible copy, unchanged original bytes, doubled lines, explicit encoding, BOM, 4 invalid refusals",flush=True)
            page.select_option('#source','commons');page.fill('#query','Big Buck Bunny');page.click('#search')
            expect(L('#log')).to_contain_text('confirm sharing')
            assert not requests and not errors,(requests,errors)
            print('PASS',ctx.browser.version,'isolated Archive permission' if '--archive-grant' in sys.argv else 'release manifest, no grant', '· local playback boundary, hide, no external requests',flush=True)
            page.get_by_text('Access and credits',exact=True).click()
            if '--archive-grant' not in sys.argv:
                page.click('#revoke')
                expect(L('#notice')).to_contain_text('Optional permissions cleared')
                page.fill('#query','Big Buck Bunny')
            if '--live' in sys.argv:
                page.check('#rights');page.click('#search')
                expect(L('#log')).not_to_have_text('Searching…',timeout=24000)
                print('lookup',L('#log').text_content(),flush=True)
                page.locator('#results button').first.click()
                expect(L('#info')).to_contain_text('cues',timeout=24000)
                expect(L('#log')).to_contain_text('Loaded',timeout=24000)
                with page.expect_download() as e:page.click('#save')
                assert b'-->' in e.value.path().read_bytes()
                assert requests and all(r.startswith('https://commons.wikimedia.org/w/api.php?') and 'Private' not in r for r in requests)
                print('PASS live Commons search, title review, Wasm parse and original SRT download',flush=True)
                page.select_option('#source','free')
                page.fill('#query','Sintel')
                page.click('#search')
                expect(L('#log')).not_to_have_text('Searching…',timeout=22000)
                print('multi',L('#log').text_content(),flush=True)
                L('#results .row').filter(has_text='tsdb · Sintel').first.locator('button').click()
                expect(L('#log')).to_contain_text('Loaded',timeout=18000)
                print('PASS live five-source search and The Subtitle DB SRT through Wasm',flush=True)
                page.select_option('#source','tsdb')
                page.click('#find')
                expect(L('#log')).to_contain_text('Automatically loaded',timeout=35000)
                print('PASS automatic TSDB',flush=True)
                if '--archive-grant' in sys.argv:
                    for source,title in [('blender','Sintel'),('blender','Tears of Steel'),('nasa','We Are Going')]:
                        page.select_option('#source',source)
                        page.fill('#query',title)
                        page.click('#find')
                        expect(L('#log')).to_contain_text('Automatically loaded',timeout=35000)
                        expect(L('#info')).to_contain_text('cues')
                        print('PASS automatic',source,title,L('#info').text_content(),flush=True)
                page.select_option('#source','archive')
                page.fill('#query','Inane Debates')
                page.click('#search')
                expect(L('#log')).not_to_have_text('Searching…',timeout=24000)
                print('archive lookup',L('#log').text_content(),flush=True)
                if '--archive-grant' not in sys.argv:
                    expect(page.locator('#results button').first).to_be_visible()
                    print('PASS live archive result, download requires explicit browser permission',flush=True)
                    return
                page.locator('#results button').first.click()
                expect(L('#log')).not_to_have_text('Checking track…',timeout=35000)
                print('archive download',L('#log').text_content(),flush=True)
                expect(L('#log')).to_contain_text('Loaded')
                expect(L('#info')).to_contain_text('16 cues')
                print('PASS live Archive CC metadata, edition selection and SRT parse',flush=True)
            return
        expect(L('#query')).to_have_value('Private episode')
        expect(L('#time')).to_have_text('13.000 s')
        page.click('#native');expect(L('#info')).to_contain_text('No single')
        page.set_input_files('#file','fixtures/expected.srt')
        expect(L('#info')).to_contain_text('2 cues')
        page.click('#show')
        expect(L('#caption')).to_contain_text('witness')
        video.evaluate('v.playbackRate=2;v.play()')
        expect(L('#caption')).to_contain_text('sister')
        video.evaluate('v.pause();v.currentTime=13')
        expect(L('#caption')).to_contain_text('witness')
        video.evaluate("""window.original=v.addTextTrack('subtitles','Original','en');
          original.addCue(new VTTCue(12,17,'Owned fixture'));original.mode='showing'""")
        expect(L('#caption')).to_be_empty()
        page.click('#native');expect(L('#info')).to_contain_text('1 cues')
        assert video.evaluate("original.mode")=='showing'
        video.evaluate("original.mode='hidden'")
        expect(L('#show')).to_be_enabled()
        page.click('#show');expect(L('#caption')).to_contain_text('Owned fixture')
        page.check('#auto')
        expect(L('#log')).to_contain_text('No catalog query')
        assert not requests
        page.uncheck('#auto')
        if '--live' not in sys.argv:
            video.evaluate("original.mode='showing'")
            expect(L('#show')).to_be_disabled()
            page.uncheck('#authorized')
            expect(L('#notice')).to_contain_text('withdrawn')
            expect(L('#save')).to_be_disabled()
            assert video.evaluate("v.controls&&original.mode==='showing'&&original.activeCues.length===1&&v.paused")
            video.evaluate("original.mode='hidden'")
            page.check('#authorized');page.click('#connect')
            expect(L('#query')).to_have_value('Private episode')
            page.set_input_files('#file','fixtures/expected.srt')
            expect(L('#info')).to_contain_text('2 cues')
            page.click('#show')
            for rate in [0.75,1.25,2]:
                for when,line in [(15.1,'my sister.'),(15.099,'The only witness was'),(17.2,''),(13,'The only witness was')]:
                    video.evaluate('([r,s])=>{v.pause();v.playbackRate=r;v.currentTime=s}',[rate,when])
                    expect(L('#time')).to_have_text(f'{when:.3f} s')
                    expect(L('#caption')).to_have_text(line)
            print('PASS revoked authorization mid-cue, native survives, reconnect, exact boundaries and backward seek at three speeds')
        video.evaluate("document.title='Next episode'")
        expect(L('#query')).to_have_value('')
        expect(L('#caption')).to_be_empty()
        assert not requests and not errors,(requests,errors)
        print('PASS',ctx.browser.version,'isolated owned-origin grant, title, live clock, rate, seek, native deference, readable cue, episode reset',flush=True)
        if '--live' in sys.argv:return
        # The remaining checks use only intercepted traffic, with a fictional video.
        video.evaluate("original.mode='disabled';document.title='Fixture Film'")
        duration=video.evaluate("v.duration")
        calls=[]
        def reply(route):
            url=route.request.url
            calls.append(url)
            if '/v1/by-title?' in url:
                return route.fulfill(json=dict(title=dict(name='Fixture Film',year=2020),
                  subtitles=dict(items=[dict(language='en',format='srt',bytes=100,cues=1,
                  duration_s=duration,download_url='https://api.thesubtitledb.org/get/'+key)
                  for key in ['bad1','short2','good3']])))
            if '/get/' in url:
                end=int(duration) if 'good3' in url else 1
                srt=f'1\n00:00:00,000 --> 00:{end//60:02}:{end%60:02},000\nFixture.\n'
                return route.fulfill(body='invalid' if 'bad1' in url else srt)
            return route.fulfill(status=503,body='unavailable')
        page.route('https://**/*',reply)
        page.check('#auto')
        page.check('#authorized')
        page.click('#connect')
        expect(L('#log')).to_contain_text('Automatically loaded')
        expect(L('#log')).to_contain_text('Unavailable')
        assert len([u for u in calls if '/get/' in u])==3 and not errors,(calls,errors)
        assert all('Private' not in u and 'owned.example' not in u and '13.00' not in u for u in calls)
        expect(L('#caption')).to_be_empty()
        assert page.evaluate("""()=>{
          const test=(q,i)=>candidateScore({title:'Fixture Film',year:2020,...i},q)<0;
          return test('Fixture Film 2021',{})&&test('Fixture Film S01E01',{})&&
            test('Different title',{})&&test('Fixture Film',{seconds:1})&&test('Fixture Film',{seconds:90000})
        }""")
        page.click('#stop')
        expect(L('#save')).to_be_disabled()
        assert not page.is_checked('#auto')
        calls.clear()
        page.check('#authorized');page.click('#connect')
        expect(L('#query')).to_have_value('Fixture Film')
        assert not calls
        print('PASS intercepted automatic lookup on attach, 503, damaged and truncated files, mismatches, hidden result, consent reset')
        # Ordinary same-origin players. The selection never follows a replacement element.
        page.click('#stop')
        video.evaluate("""async()=>{
            v.pause();v.currentTime=13;
            const host=document.createElement('div');document.body.append(host);
            window.root=host.attachShadow({mode:'open'});
            root.append(v)
        }""")
        def attach():
            page.check('#authorized');page.click('#connect')
            expect(L('#query')).to_have_value('Fixture Film')
            expect(L('#manualRate')).to_be_disabled()
        attach()
        expect(L('#time')).to_have_text('13.000 s')
        video.evaluate('v.currentTime=17.2')
        expect(L('#time')).to_have_text('17.200 s')
        page.click('#stop')
        video.evaluate("""async()=>{
            window.frame=document.createElement('iframe');
            frame.src='/frame';document.body.append(frame);
            await new Promise(r=>frame.onload=r);
            const doc=frame.contentDocument;
            window.inside=doc.querySelector('video');inside.src=v.currentSrc;
            await new Promise(r=>inside.onloadedmetadata=r);
            inside.currentTime=5;
            await new Promise(r=>inside.onseeked=r)
        }""")
        page.check('#authorized');page.click('#connect')
        expect(L('#notice')).to_contain_text('manual title')
        video.evaluate("inside.play()")
        attach()
        video.evaluate("inside.pause();inside.currentTime=11")
        expect(L('#time')).to_have_text('11.000 s')
        video.evaluate("frame.remove()")
        expect(L('#query')).to_have_value('')
        assert not page.is_checked('#auto')
        page.fill('#start','9')
        page.select_option('#manualRate','2')
        page.click('#play')
        page.wait_for_timeout(550)
        page.click('#play')
        actual=float(page.locator('#start').input_value())
        assert 9.90<actual<12,actual
        assert not calls and not errors,(calls,errors)
        print('PASS open shadow DOM, ambiguous idle players refused, sole playing same-origin frame, detach on removal, manual 2x',flush=True)
    finally:ctx.close()
with sync_playwright() as p:
 for granted in [False,True]:exercise(p,granted)
