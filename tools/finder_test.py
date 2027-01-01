"""Exercise packaged desktop and Local lookup in isolated browser profiles."""
from playwright.sync_api import sync_playwright,expect
from pathlib import Path
from tempfile import TemporaryDirectory
import sys, os, zipfile, hashlib, json

browsers=[Path(os.environ['LOCALAPPDATA'])/'ms-playwright/chromium-1248/chrome-win64/chrome.exe',
          Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')]
def run(p,exe,kind):
    with TemporaryDirectory() as d:
        root=Path(d)
        folder=root/'app'
        archive=Path(f'build/NoSpoil-{kind}-0.8.1.zip')
        if '--local' in sys.argv:
            archive=Path(f'build/NoSpoil-{kind}-local.zip')
        with zipfile.ZipFile(archive) as z:z.extractall(folder)
        args=['--disable-background-networking','--mute-audio']
        url=(folder/'index.html').as_uri()
        if kind!='desktop':
            args.extend([f'--disable-extensions-except={folder}',f'--load-extension={folder}'])
            key=hashlib.sha256(str(folder).encode('utf-16le')).hexdigest()[:32]
            url='chrome-extension://'+''.join(chr(97+int(c,16)) for c in key)+'/index.html'
        ctx=p.chromium.launch_persistent_context(root/'profile',executable_path=exe,headless=True,args=args)
        page=ctx.pages[0]
        page.set_default_timeout(7000)
        net=[]; errors=[]
        page.on('request',lambda r:net.append(r.url) if r.url.startswith('http') else None)
        page.on('pageerror',lambda e:errors.append(str(e)))
        if '--debug' in sys.argv:page.on('console',lambda entry:print(entry.text[:220],flush=True))
        try:
            page.goto(url)
            page.set_input_files('#media',dict(name='private-name.mp4',mimeType='video/mp4',buffer=Path('research/lab/demo.mp4').read_bytes()))
            page.click('#findOnline')
            f=page.frame_locator('#catalogFrame iframe')
            expect(f.locator('#sendTrack')).to_be_visible()
            f.locator('#query').fill('Big Buck Bunny')
            f.locator('#source').select_option('commons')
            f.locator('#search').click()
            expect(f.locator('#log')).to_contain_text('confirm sharing')
            assert not net and not errors,(net,errors)
            f.locator('#rights').check()
            if '--live' in sys.argv:
                f.locator('#search').click()
                f.locator('#results button').first.click(timeout=25000)
                expect(f.locator('#log')).to_contain_text('Loaded',timeout=25000)
                assert all(u.startswith('https://commons.wikimedia.org/') for u in net),net
                print('PASS public Commons',kind,flush=True)
                f.locator('#source').select_option('tsdb')
                f.locator('#query').fill('Sintel')
            else:
                def route(r):
                    if '/v1/by-title?' in r.request.url:
                        return r.fulfill(json=dict(title=dict(name='Example'),subtitles=dict(items=[
                            dict(language='en',format='srt',bytes=150,cues=2,download_url='https://api.thesubtitledb.org/get/example')])))
                    if '/get/example' in r.request.url:return r.fulfill(body=Path('fixtures/expected.srt').read_bytes())
                    return r.fulfill(status=503)
                page.route('https://**/*',route)
                f.locator('#source').select_option('free')
                f.locator('#query').fill('Example')
            f.locator('#find').click()
            expect(f.locator('#log')).to_contain_text('Automatically loaded',timeout=35000)
            assert net and not any('private-name' in url or '.mp4' in url for url in net)
            f.locator('#sendTrack').click()
            expect(page.locator('#trackState')).to_contain_text('cues')
            expect(page.locator('#catalog')).not_to_be_visible()
            assert not errors,errors
            count=len(net)
            page.click('#findOnline')
            # The new frame can expose empty form defaults before its keyboard listener is ready.
            expect(f.locator('#sendTrack')).to_be_visible()
            expect(f.locator('#query')).to_have_value('')
            expect(f.locator('#rights')).not_to_be_checked()
            f.locator('#query').press('Escape')
            expect(page.locator('#catalog')).not_to_be_visible()
            assert len(net)==count
            if '--local' in sys.argv and '--live' not in sys.argv:
                # Exercise each installed build after dismissing a catalog.
                # Run the combined local detector without any network.
                ctx.set_offline(True)
                page.click('#edit')
                page.click('#warning button[value=ok]')
                page.select_option('#written','en')
                body=('1\n00:00:01,000 --> 00:00:03,000\nWhat did she find inside the vault?\n\n'
                      '2\n00:00:03,000 --> 00:00:06,000\nShe found a second passport.\n\n'
                      '3\n00:00:06,000 --> 00:00:09,000\nపాస్‌వర్డ్ ఏంటి?\n\n'
                      '4\n00:00:09,000 --> 00:00:11,000\nనీలి తామర.\n\n'
                      '5\n00:00:11,000 --> 00:00:13,000\nఆ evidence ఎక్కడ దాచారు?\n\n'
                      '6\n00:00:13,000 --> 00:00:15,000\nవంతెన కింద.\n\n'
                      '7\n00:00:15,000 --> 00:00:17,000\nWhere is the missing key?\n\n'
                      '8\n00:00:17,000 --> 00:00:19,000\nUnder the bridge.\n').encode()
                page.set_input_files('#track',dict(name='review.srt',mimeType='text/plain',buffer=body))
                expect(page.locator('#trackState')).to_contain_text('8 cues')
                expect(page.locator('#dialogueStatus')).to_contain_text('3 review flags')
                for phrase in ['a second passport.','నీలి తామర.','వంతెన కింద.']:
                    page.click('#nextDialogue')
                    expect(page.locator('#dialogue mark')).to_have_text(phrase)
                page.click('#view')
                assert 'passport' not in page.locator('body').inner_text()
                assert page.evaluate("mode()==='original'&&project.marks.length===0")
                assert len(net)==count and not errors
                print('PASS',kind,'offline English and Telugu highlights and no automatic edits',flush=True)
            print('PASS',kind,ctx.browser.version,'live' if '--live' in sys.argv else 'intercepted',
                  'no query before consent, automatic fetch, import, clear, no video name sent',
                  hashlib.sha256(archive.read_bytes()).hexdigest(),flush=True)
        finally:ctx.close()
with sync_playwright() as p:
    for exe in browsers:
        for kind in ['desktop','extension','companion']:run(p,exe,kind)
