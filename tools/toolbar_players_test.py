"""Unmodified toolbar action against real, locally hosted player packages and owned video."""
from pathlib import Path
from platform_cases import CASES
from playwright.sync_api import sync_playwright, expect
from urllib.parse import urlsplit
import base64, hashlib, json, tempfile, os, sys, tarfile, zipfile, time

lab=Path('research/lab')
work=Path('build/action-checks')
work.mkdir(parents=True,exist_ok=True)
package=Path('build/NoSpoil-companion-local.zip')
pins={
 'media-chrome-4.19.5':('iMn1PJsQrgkgBoKLkxVKiaO9c57y84rVqQzN84IXpPvVR9t62bgqVB1nKhuDND1Y1POKhSJLHXfH2+ESX0C1yg==','iife/all.js'),
 'plyr-3.8.5':('SqGU1s76fq4lI8ABYhi1uxwrcLGYqmyiMazFAUIOQKKwt6S7FfflEMljLaM3SV8HUUb1KdZ04FY/SNFRpPZHUw==','plyr.css plyr.min.js plyr.svg'),
 'video.js-8.24.2':('Ya8gFnxWxr/m8YYdOOjOqsAVLtbZ4/RI6Vpqn4KoAFdKBjl8vy5KXF/n7Z4GqPtArBG05/Z71WX6/gZS3HWLbg==','video-js.min.css video.min.js'),
 'shaka-player-5.4.0':('Tgf52Nh+ui9rdRC47Noqeb/ii2bUYQl3WoqgqvJgpEnBkaUftScqAY37JYOGu8uXdGXGqaamCnpE9/opR+jdnA==','controls.css shaka-player.ui.js')
}
extras={
 'artplayer-5.4.0':('2B+plbx8N2yNsjK4nJU3+EOG8TULm1LRZk/QPkWRAMEX2Ee/MSnZG/WJYz8kcoZxZuLKcQ3uXifqLuPxZOH29A==','artplayer.js'),
 'dplayer-1.27.1':('2laBMXs5V1B9zPwJ7eAIw/OBo+Xjvy03i4GHTk3Cg+IWbrq8rKMFO0fFr6ClAYotYOCcFGOvaJDkOZcgKllsCA==','DPlayer.min.js'),
 'xgplayer-3.0.28':('CNTTCKgo/XLU/PTKxotJcOQWU82Plcky7JMocFhnjl4ZvQuKsk82LcU/BmIhVFoU4zQKxdKFgqZPe/u9Yx2vNg==','index.min.css index.min.js')
}
if '--extra' in sys.argv or '--only' in sys.argv or '--libraries' in sys.argv:
    pins.update(extras)
assets={'none.css':b''}
for pkg,(digest,files) in pins.items():
    source=lab/'players-local'/(pkg+'.tgz')
    assert hashlib.sha512(source.read_bytes()).digest()==base64.b64decode(digest)
    with tarfile.open(source) as tar:
        for file in files.split():
            assets[file]=tar.extractfile('package/dist/'+file).read()
assets['demo.mp4']=(lab/'demo.mp4').read_bytes()
vidstack=lab/'players-local/vidstack-1.15.7.tgz'
if vidstack.exists():
    captions=lab/'players-local/media-captions-1.0.4.tgz'
    assert hashlib.sha512(captions.read_bytes()).digest()==base64.b64decode('cyDNmuZvvO4H27rcBq2Eudxo9IZRDCOX/I7VEyqbxsEiD2Ei7UYUhG/Sc5fvMZjmathgz3fEK7iAKqvpY+Ux1w==')
    with tarfile.open(captions) as tar:
        for member in tar:
            if member.isfile() and member.name.startswith('package/dist/') and member.name.endswith('.js'):
                assets['captions/'+member.name[8:]]=tar.extractfile(member).read()
    icons=lab/'players-local/media-icons-1.1.5.tgz'
    assert hashlib.sha512(icons.read_bytes()).digest()==base64.b64decode('zu3CjKRs63ybLLWPomRRgTDyYiSrk2bRRgw97ZmN3FGXuo9qUUhBSfYwnjmvSdLG2JOJfAwzDz99bPATSY81DQ==')
    with tarfile.open(icons) as tar:
        for member in tar:
            if member.isfile() and member.name.startswith('package/dist/') and member.name.endswith('.js'):
                assets[member.name[8:]]=tar.extractfile(member).read()
    assert hashlib.sha512(vidstack.read_bytes()).digest()==base64.b64decode('Zx6cXtEjrZ9VVnztR38qK3yZFfyjXP/ZlVeo2PO8O67QvJa/CV/2o2fTOdTU5QoWzLaXT9ugDoPSfWKkjBs5Uw==')
    with tarfile.open(vidstack) as tar:
        for member in tar:
            if member.isfile() and member.name.startswith(('package/cdn/','package/player/styles/')) and member.name.endswith(('.js','.css')):
                assets[member.name[8:]]=tar.extractfile(member).read()
players={
 'vidstack':None,
 'mediachrome':('none.css','iife/all.js',"""const mc=document.createElement('media-controller');
 mc.style.cssText='width:800px;height:450px';v.slot='media';v.parentElement.append(mc);mc.append(v);
 mc.insertAdjacentHTML('beforeend','<media-settings-menu hidden><media-settings-menu-item>Settings</media-settings-menu-item></media-settings-menu><media-control-bar><media-play-button></media-play-button><media-mute-button></media-mute-button><media-time-range></media-time-range><media-settings-menu-button></media-settings-menu-button><media-fullscreen-button></media-fullscreen-button></media-control-bar>');
 await customElements.whenDefined('media-settings-menu-button')"""),
 'plyr':('plyr.css','plyr.min.js',"""window.p=new Plyr(v,{storage:{enabled:false},iconUrl:'/plyr.svg',loadSprite:false,
 controls:['play','progress','current-time','volume','settings','fullscreen'],settings:['speed']})"""),
 'videojs':('video-js.min.css','video.min.js',"""v.className='video-js';window.p=videojs(v,{controls:true,width:800,height:450,playbackRates:[.5,1,2]})"""),
 'shaka':('controls.css','shaka-player.ui.js',"""shaka.polyfill.installAll();const p=new shaka.Player();await p.attach(v);
 window.ui=new shaka.ui.Overlay(p,document.querySelector('section'),v); await p.load('/demo.mp4')""")
}
if '--extra' in sys.argv or '--only' in sys.argv or '--libraries' in sys.argv:
    players.update({
 'artplayer':('none.css','artplayer.js',"""v.remove();const box=document.createElement('div');box.style.cssText='width:100%;height:100%';document.querySelector('section').append(box);window.p=new Artplayer({container:box,url:'/demo.mp4',setting:true,playbackRate:true,fullscreen:true,muted:true,lang:'en'});window.v=p.video"""),
 'dplayer':('none.css','DPlayer.min.js',"""v.remove();window.p=new DPlayer({container:document.querySelector('section'),video:{url:'/demo.mp4'},lang:'en',preload:'auto'});window.v=p.video;v.muted=true"""),
 'xgplayer':('index.min.css','index.min.js',"""v.remove();window.p=new Player({el:document.querySelector('section'),url:'/demo.mp4',width:800,height:450,muted:true,lang:'en',playbackRate:[0.5,1,2]});window.v=p.video;v.muted=true;v.src='/demo.mp4';v.load()"""),
    })
def serve(route):
    url=urlsplit(route.request.url)
    if url.hostname!='owned.example.invalid':
        return route.abort()
    name=url.path[1:]
    if name=='demo.mp4':
        body=assets[name]
        headers={'Accept-Ranges':'bytes'}
        requested=route.request.headers.get('range')
        if requested:
            first,last=requested.removeprefix('bytes=').split('-')
            a=int(first);b=min(int(last) if last else len(body)-1,len(body)-1)
            headers['Content-Range']=f'bytes {a}-{b}/{len(body)}'
            body=body[a:b+1]
        return route.fulfill(status=206 if requested else 200,headers=headers,body=body,content_type='video/mp4')
    if name in assets:
        return route.fulfill(body=assets[name],content_type={'.js':'application/javascript','.css':'text/css','.mp4':'video/mp4','.svg':'image/svg+xml'}[Path(name).suffix])
    if name not in players:return route.fulfill(status=404)
    if name=='vidstack':
        assert vidstack.exists(),'Install the pinned Vidstack test archive'
        return route.fulfill(content_type='text/html',body="""<!doctype html><meta charset="utf-8"><title>Owned test</title>
        <meta property="og:title" content="Fixture Film">
        <link rel="stylesheet" href="/player/styles/default/theme.css">
        <link rel="stylesheet" href="/player/styles/default/layouts/video.css">
        <style>body{margin:0;background:#111}section,media-player{width:800px;height:450px}</style>
        <section><media-player title="Fixture Film" src="/demo.mp4" muted load="eager">
        <media-provider></media-provider><media-video-layout></media-video-layout></media-player></section>
        <script type="importmap">{"imports":{"https://cdn.jsdelivr.net/npm/media-icons@1.1.5/dist/cdn.js/+esm":"/dist/cdn.js","https://cdn.jsdelivr.net/npm/media-captions@1.0.4/dist/prod.js/+esm":"/captions/dist/prod.js"}}</script>
        <script type="module">
        import '/cdn/with-layouts/vidstack.js';
        const timer=setInterval(()=>{
           window.v=document.querySelector('video');
           if(v&&document.querySelector('media-menu-button[aria-label="Settings"]')){
              v.muted=true;window.done=true;clearInterval(timer)
           }
        },60)</script>""")
    css,js,init=players[name]
    route.fulfill(content_type='text/html',body=f"""<!doctype html><meta charset="utf-8"><title>Owned test</title>
    <meta property="og:title" content="Fixture Film"><link rel="stylesheet" href="/{css}">
    <style>body{{margin:0;background:#111}}section,video{{width:800px;height:450px}}section{{position:relative}}</style>
    <section><video muted playsinline preload="auto" {'src="/demo.mp4"' if name!='shaka' else ''}></video></section>
    <script src="/{js}"></script><script>window.v=document.querySelector("video");
    (async()=>{{{init};window.done=true}})().catch(e=>window.failed=String(e))</script>""")
def activate(ctx,cdp,ext,page):
    page.bring_to_front()
    tab=next(t['targetId'] for t in cdp.send('Target.getTargets',dict(filter=[dict(type='tab')]))['targetInfos'] if t['type']=='tab' and t['url']==page.url)
    cdp.send("Extensions.triggerAction",dict(id=ext['id'],targetId=tab))
def pipeline(page,ctx,cdp,ext,kind):
    import imageio_ffmpeg, subprocess
    with tempfile.TemporaryDirectory() as d:
        silent=Path(d)/'silent.mp4'
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-loglevel','error','-f','lavfi','-i',
            'color=c=0x182939:s=320x180:r=1:d=720','-c:v','libx264','-g','2','-pix_fmt','yuv420p',
            '-movflags','+faststart',str(silent)],check=True)
        assets['demo.mp4']=silent.read_bytes()
    def open_player(episode):
        page.goto('https://owned.example.invalid/plyr')
        page.wait_for_function('window.done&&v.readyState>=1')
        page.evaluate("""episode=>{
           document.title='Private canary';
           document.querySelector('meta[property="og:title"]').content='Sintel (2010)';
           if(episode){
             const add=data=>{const e=document.createElement('script');e.type='application/ld+json';
               e.textContent=JSON.stringify(data);document.head.append(e);return e};
             add({'@graph':[{'@type':'TVSeries','@id':'#show','name':'Fixture Film'},
                 {'@type':'TVSeason','@id':'#s',partOfSeries:{'@id':'#show'},seasonNumber:2}]});
             window.episode=add({'@type':'TVEpisode',partOfSeason:{'@id':'#s'},episodeNumber:4})
           }
        }""",episode)
        with ctx.expect_page(timeout=6000) as opened:activate(ctx,cdp,ext,page)
        client=opened.value
        client.wait_for_load_state()
        return client
    dock=page.locator('span:has(+ [data-plyr=settings])')
    client=open_player(True)
    pending=[]
    def delay(route):
        url=route.request.url
        if '/by-title/season/2/episode/4?' in url:
            route.fulfill(json=dict(title=dict(name='Fixture Film'),subtitles=dict(items=[
              dict(language='en',format='srt',bytes=80,cues=1,duration_s=660,download_url='https://api.thesubtitledb.org/get/good4')])))
        elif '/get/good4' in url:pending.append(route)
        else:route.fulfill(status=503)
    client.route('https://**/*',delay)
    client.click('#quick')
    expect(client.locator('#query')).to_have_value('Fixture Film S02E04')
    for _ in range(100):
        if pending:break
        page.wait_for_timeout(50)
    assert len(pending)==1,client.locator('#log').text_content()
    page.evaluate("episode.textContent=JSON.stringify({...JSON.parse(episode.textContent),episodeNumber:5})")
    expect(client.locator('#notice')).to_contain_text('Connection ended')
    pending[0].fulfill(body='1\n00:10:50,000 --> 00:11:00,000\nStale line.\n')
    page.wait_for_timeout(500)
    expect(client.locator('#query')).to_have_value('')
    expect(client.locator('#save')).to_be_disabled()
    expect(client.locator('#info')).to_have_text('No track loaded.')
    expect(dock).to_have_count(0)
    client.close()
    print('PASS cross-script season references, episode-only transition during transfer, delayed SRT ignored',flush=True)
    client=open_player(False)
    client.click('#float')
    client.wait_for_timeout(350)
    assert client.evaluate("!!floating&&!floating.closed")
    client.click('#play')
    target=ctx.new_cdp_session(client).send('Target.getTargetInfo')['targetInfo']['targetId']
    win=cdp.send('Browser.getWindowForTarget',dict(targetId=target))['windowId']
    cdp.send('Browser.setWindowBounds',dict(windowId=win,bounds=dict(windowState='minimized')))
    client.wait_for_timeout(350)
    read="()=>[document.visibilityState,floating.document.visibilityState,parseFloat(floating.document.getElementById('time').textContent)]"
    if '--headed' in sys.argv:
        import win32gui,win32process
        pid=next(e['id'] for e in cdp.send('SystemInfo.getProcessInfo')['processInfo'] if e['type']=='browser')
        def iconic():
            ids=[]
            def inspect(h,_):
                if win32process.GetWindowThreadProcessId(h)[1]==pid and win32gui.IsIconic(h) and 'Companion' in win32gui.GetWindowText(h):ids.append(h)
                return True
            win32gui.EnumWindows(inspect,None)
            return ids
        assert iconic(),cdp.send('Browser.getWindowBounds',dict(windowId=win))
        print('PASS OS confirms minimized Companion window',flush=True)
    elif not client.evaluate("document.hidden"):
        print('Headless minimize left controller visible. Simulating hidden controller and stopped parent animation frames.',flush=True)
        client.evaluate("""()=>{Object.defineProperty(document,'hidden',{value:true,configurable:true});
           window.requestAnimationFrame=()=>0}""")
    first=client.evaluate(read)
    client.wait_for_timeout(1200)
    last=client.evaluate(read)
    print('controller and floating visibility, seconds',first,last,flush=True)
    assert last[2]-first[2]>.8
    print('PASS floating view clock advanced independently',flush=True)
    cdp.send('Browser.setWindowBounds',dict(windowId=win,bounds=dict(windowState='normal')))
    if '--headed' in sys.argv:
        client.wait_for_timeout(350)
        assert not iconic()
        print('PASS OS restored Companion window',flush=True)
    client.evaluate("$('stop').click()")
    client.close()
    if '--headed' in sys.argv:
        client=open_player(False)
        page.evaluate("""()=>{const t=v.addTextTrack('subtitles','Fixture','en');t.mode='hidden';t.addCue(new VTTCue(0,20,'Fullscreen line.'))}""")
        client.route('https://**/*',lambda r:r.abort())
        client.click('#quick')
        client.click('#show')
        expect(client.locator('#caption')).to_have_text('Fullscreen line.')
        expect(dock).to_have_count(1)
        page.bring_to_front()
        page.evaluate('v.requestFullscreen()')
        page.wait_for_timeout(700)
        assert page.evaluate('document.fullscreenElement===v')
        expect(dock).to_have_count(0)
        page.evaluate('document.exitFullscreen()')
        expect(dock).to_have_count(1)
        client.click('#stop')
        expect(dock).to_have_count(0)
        client.close()
        print('PASS video element fullscreen, dock removed and restored on exit',flush=True)
    if '--live' not in sys.argv:return
    client=open_player(False)
    client.click('#quick')
    expect(client.locator('#query')).to_have_value('Sintel 2010')
    expect(client.locator('#log')).to_contain_text('Automatically loaded',timeout=46000)
    expect(client.locator('#info')).to_contain_text('cues')
    expect(client.locator('#caption')).to_be_empty()
    expect(dock).to_have_count(1)
    print('live lookup',client.locator('#info').text_content(),flush=True)
    client.screenshot(path=work/(kind+'-follow.png'))
    client.click('#show')
    page.evaluate("n=>v.currentTime=n",client.evaluate("(cues[1].start+cues[1].end)/2e6"))
    expect(client.locator('#caption')).not_to_be_empty()
    page.evaluate("v.play()")
    expect(client.locator('#state')).to_have_text('Following tab')
    page.wait_for_timeout(250)
    page.evaluate("v.pause();v.currentTime=0")
    expect(client.locator('#state')).to_have_text('Paused')
    expect(client.locator('#caption')).to_be_empty()
    client.close()
    expect(dock).to_have_count(0,timeout=6500)
    print('PASS real public SRT on synthetic video, show, seek, playback, pause, rewind, popup close',flush=True)

def access(page,ctx,cdp,ext,kind):
    page.goto('https://owned.example.invalid/shaka')
    page.wait_for_function('window.done&&v.readyState>=1')
    page.evaluate("""()=>{
       const nt=v.addTextTrack('subtitles','Fixture','en');nt.mode='hidden';
       nt.addCue(new VTTCue(0,15,'First line.'))
    }""")
    with ctx.expect_page(timeout=6000) as opened:activate(ctx,cdp,ext,page)
    panel=opened.value
    panel.wait_for_load_state()
    panel.route('https://**/*',lambda r:r.abort())
    panel.evaluate((lab/'a11y/node_modules/axe-core/axe.min.js').read_text('utf8'))
    for w in (535,320):
        panel.set_viewport_size(dict(width=w,height=810))
        if w==320:
            panel.click('#quick')
            expect(panel.locator('#log')).to_contain_text('No catalog query')
            panel.click('#show')
            expect(panel.locator('#caption')).to_have_text('First line.')
        panel.evaluate('scrollTo(0,0)')
        panel.screenshot(path=work/(kind+'-panel-'+str(w)+'.png'))
        result=panel.evaluate("""async()=>{
          const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}});
          return {version:axe.version,checks:r.passes.length,manual:r.incomplete.map(i=>i.id),
           violations:r.violations.map(v=>({id:v.id,impact:v.impact,targets:v.nodes.map(n=>n.target)})),
           width:document.documentElement.scrollWidth}
        }""")
        print(kind,w,result,flush=True)
        assert result['width']<=w and not result['violations']
        assert panel.locator('#language').evaluate('el=>el.clientWidth>=140')
    print('PASS toolbar panel and active narrow display',flush=True)
    panel.close()

def removal(page,ctx,cdp,ext,kind):
    page.goto('https://owned.example.invalid/plyr')
    page.wait_for_function('window.done&&v.readyState>=1')
    page.evaluate("""()=>{
        window.nt=v.addTextTrack('subtitles','Fixture','en');nt.mode='hidden';
        nt.addCue(new VTTCue(0,15,'Removal test line.'))
    }""")
    with ctx.expect_page(timeout=6000) as opened:activate(ctx,cdp,ext,page)
    client=opened.value
    client.wait_for_load_state()
    client.route('https://**/*',lambda r:r.abort())
    client.click('#quick')
    expect(client.locator('#log')).to_contain_text('No catalog query')
    client.click('#show')
    expect(client.locator('#caption')).to_have_text('Removal test line.')
    dock=page.locator("span:has(+ [data-plyr=settings])")
    expect(dock).to_have_count(1)
    page.wait_for_timeout(400)
    ax=ctx.new_cdp_session(page)
    def displayed():
        return any(n.get('name',{}).get('value')=='Removal test line.' for n in ax.send('Accessibility.getFullAXTree')['nodes'])
    assert displayed()
    # Only the unpacked test copy in the temporary user data directory.
    cdp.send('Extensions.uninstall',dict(id=ext['id']))
    page.wait_for_timeout(2000)
    assert not any(x['id']==ext['id'] for x in cdp.send('Extensions.getExtensions')['extensions'])
    print(kind,'after removal, dock nodes',dock.count(),'caption visible',displayed(),flush=True)
    assert not displayed() and not dock.is_visible()
    assert page.evaluate("v.paused&&nt.mode==='hidden'&&nt.cues.length===1")
    menu=page.get_by_role('button',name='Settings',exact=True)
    menu.click()
    expect(menu).to_have_attribute('aria-expanded','true')
    menu.click()
    page.evaluate("v.play()")
    assert page.evaluate("!v.paused")
    print('PASS remove mid-cue, player settings and playback still usable, original track intact',flush=True)

def review_test(page,ctx,cdp,ext,kind):
    page.goto('https://owned.example.invalid/plyr')
    page.wait_for_function('window.done&&v.readyState>=1')
    with ctx.expect_page(timeout=6000) as opened:activate(ctx,cdp,ext,page)
    client=opened.value
    client.wait_for_load_state()
    client.set_default_timeout(6000)
    errors=[];net=[]
    client.on('pageerror',lambda e:errors.append(str(e)))
    client.route('https://**/*',lambda r:(net.append(r.request.url),r.abort()))
    def load(lines):
        raw=''.join(f'{i+1}\n00:{2*i//60:02}:{2*i%60:02},000 --> 00:{(2*i+1)//60:02}:{(2*i+1)%60:02},900\n{line}\n\n' for i,line in enumerate(lines)).encode()
        client.set_input_files('#file',dict(name='private.srt',mimeType='text/plain',buffer=raw))
        expect(client.locator('#scanState')).to_contain_text('Local check complete')
        return raw
    client.select_option('#language','te')
    lines=['A quiet room.','The killer was my brother.','ఎవరు వచ్చారు?','మా అక్క.','The traitor is Priya.']
    raw=load(lines)
    flags=client.evaluate("reviewFlags.map(f=>f.cue)")
    print('review cue IDs',flags,flush=True)
    assert flags==[2,4,5] and not net
    assert all(line not in client.locator('body').inner_text() for line in lines)
    assert not client.evaluate('visible') and not errors,errors
    with client.expect_download() as dl:client.click('#save')
    assert dl.value.path().read_bytes()==raw
    with ctx.expect_page(timeout=6000) as opened:client.click('#inspectTrack')
    editor=opened.value
    editor.on('pageerror',lambda e:errors.append(str(e)))
    editor.set_default_timeout(5500)
    expect(editor.locator('#warning')).to_be_visible()
    assert editor.url.endswith('/index.html')
    assert not any(line in editor.locator('body').inner_text() for line in lines)
    assert editor.evaluate('incomingReview?.flags?.length')==3
    editor.click('#warning button[value=cancel]')
    expect(editor.locator('#desk')).to_be_hidden()
    editor.click('#edit')
    editor.click('#warning button[value=ok]')
    expect(editor.locator('#dialogueStatus')).to_contain_text('3 review flags')
    editor.click('#nextDialogue')
    expect(editor.locator('#dialogue mark')).to_have_text('my brother.')
    editor.click('#nextDialogue')
    expect(editor.locator('#dialogue mark')).to_have_text('మా అక్క.')
    assert editor.evaluate("project.marks.length===0&&mode()==='original'")
    editor.click('#view')
    assert all(line not in editor.locator('body').inner_text() for line in lines)
    editor.close()
    load(['My brother came home.','The killer was my brother.','The killer was not Asha.'])
    assert client.evaluate("reviewFlags.length===0")
    print('PASS local automatic scan, private viewer, handoff warning, cancel, highlight, no timing or byte changes, prior knowledge and negation',flush=True)
    client.select_option('#language','en')
    scene=['What did she find inside the vault?', 'She found a second passport.',
           'Where did she hide the evidence?', 'She hid it under the stairs.',
           'What was the punchline?', 'It was a ladder.',
           'Why did he betray her?', 'He did it because she knew too much.',
           'What did he find in the safe?', 'He found nothing.',
           'What is the password?', 'Blue Lantern.']
    load(scene)
    print('paired context checks',client.evaluate('reviewFlags'),flush=True)
    assert client.evaluate('reviewFlags.map(f=>f.cue)')==[2,4,6,8,12]
    assert client.evaluate("reviewFlags.map(f=>dialogueReview.excerpt(cues[f.cue-1].text,f)[1])")==[
        'a second passport.','under the stairs.','a ladder.','because she knew too much.','Blue Lantern.']
    assert all(line not in client.locator('body').inner_text() for line in scene)
    load(['She showed a second passport.', 'It was late.', 'We waited.', *scene[:2]])
    assert client.evaluate('reviewFlags.length===0')
    print('PASS secret phrases, concealed location, riddle, motive, object and longer-context veto',flush=True)
    extra=['Where did she meet him?', 'She met him inside the mansion.',
           'What did he discover?', 'He discovered the hidden ledger.',
           'What did you buy?', 'I bought a ruby pendant.',
           'Who stole her lunch?', 'The thief was a squirrel.',
           'What did she draw?', 'She drew the river.',
           'ఆమె ఏం కొంది?', 'ఆమె బంగారు ఉంగరం కొంది.',
           'What did she find?', 'She found the ledger.']
    load(extra)
    assert client.evaluate('reviewFlags.map(f=>f.cue)')==[2,4,6,8,10,12]
    assert client.evaluate("reviewFlags.map(f=>dialogueReview.excerpt(cues[f.cue-1].text,f)[1])")==[
        'inside the mansion.', 'the hidden ledger.', 'a ruby pendant.', 'a squirrel.', 'the river.', 'బంగారు ఉంగరం']
    assert not net and not errors and all(line not in client.locator('body').inner_text() for line in extra)
    print('PASS five fresh English argument cases, Telugu noun boundary and earlier mention veto',flush=True)
    reverse=['మా అన్నయ్యే హంతకుడు.', 'My sister is the traitor.', 'Mon père est le tueur.',
             '我的妈妈就是凶手。','The killer is Very Quiet.', 'మా నాన్నే ద్రోహి.', 'मेरा भाई ही कातिल है।']
    load(reverse)
    assert client.evaluate('reviewFlags.map(f=>f.cue)')==[1,2,3,4]
    assert client.evaluate("reviewFlags.map(f=>dialogueReview.excerpt(cues[f.cue-1].text,f)[1])")==[
        'హంతకుడు.', 'the traitor.', 'le tueur.', '凶手。']
    assert not net and not errors and all(line not in client.locator('body').inner_text() for line in reverse)
    print('PASS final role highlights, prior cross-language kinship and capitalized status veto',flush=True)
    admissions=['Who killed him?', 'I did.', 'అసలు హంతకుడు ఎవరు? నేనే.', 'Qui est le tueur ?', 'C’est moi.',
                'కిల్లర్ ఎవరు?', 'It was me.', 'The killer was Dina.', 'Who killed her?', 'I didn’t.']
    load([*admissions,*['We waited.']*42,*admissions])
    assert client.evaluate("reviewFlags.map(f=>f.cue)")==[2,3,5,7,8]
    assert client.evaluate("reviewFlags.map(f=>dialogueReview.excerpt(cues[f.cue-1].text,f)[1])")==[
        'I did.', 'నేనే.', 'C’est moi.', 'It was me.', 'Dina.']
    assert all(line not in client.locator('body').inner_text() for line in admissions)
    assert not net and not errors and client.evaluate('!visible')
    print('PASS multilingual admissions, 42-cue gap, source spans, no viewer leakage',flush=True)
    continuity=['The killer was my brother.', *['Still waiting.']*51,
                'మా అన్నయ్యే హంతకుడు.', 'Mi hermano es el asesino.', 'The murderer was Mira.',
                *['The road was quiet.']*36,'El asesino fue Mira.','The murderer was Nora.']
    load(continuity)
    assert client.evaluate("reviewFlags.map(f=>f.cue)")==[1,55,93]
    assert client.evaluate("reviewFlags.map(f=>dialogueReview.excerpt(cues[f.cue-1].text,f)[1])")==[
        'my brother.', 'Mira.', 'Nora.']
    assert not net and not errors and not client.evaluate('visible')
    print('PASS full track multilingual continuity, new identity retained, no automatic display',flush=True)
    client.evaluate("""()=>{const W=window.Worker;window.Worker=function(url){
      if(String(url).endsWith('languages.js'))throw Error('unavailable');return new W(url)}}""")
    client.set_input_files('#file',dict(name='sample.srt',mimeType='text/plain',buffer=raw))
    expect(client.locator('#scanState')).to_contain_text('interrupted')
    expect(client.locator('#save')).to_be_enabled()
    client.click('#stop')
    assert client.evaluate('!raw&&!dialogueJob&&!reviewFlags&&!reviewChannel')
    assert not net and not errors,errors
    client.close()
    print('PASS failed detector preserves original, clears state, zero network',flush=True)

def caption_box(page,ctx,cdp,ext,kind):
    import io,wave,random,struct
    # Non-musical noise bursts stand in for phrases. No accounts or service traffic.
    spans=[(1,3),(4,5),(8,11),(13,14),(15,18),(20,21),(23,26),(29,31),(32,33),(36,38),(40,41)]
    srt="\n\n".join(f"{i}\n00:00:{a:02},000 --> 00:00:{b:02},000\nLine {i}" for i,(a,b) in enumerate(spans,1))
    def sound(offset):
        buf=io.BytesIO()
        rng=random.Random(4)
        with wave.open(buf,"wb") as output:
            output.setparams((1,2,16000,0,"NONE",""))
            for t in range(450):
                hot=offset is not None and any(a*10<=t-offset<b*10 for a,b in spans)
                output.writeframesraw(struct.pack("<1600h",*(rng.randrange(-5000,5000) for _ in range(1600))) if hot else bytes(3200))
        return buf.getvalue()
    audio=sound(12)
    def open_box():
        with ctx.expect_page(timeout=5500) as window:activate(ctx,cdp,ext,page)
        panel=window.value
        panel.set_default_timeout(5000)
        expect(panel.locator("#quick")).to_be_visible()
        panel.route("https://**/*",lambda r:r.abort())
        return panel
    def load(panel):
        panel.set_input_files("#file",dict(name="local.srt",mimeType="text/plain",buffer=srt.encode()))
        expect(panel.locator("#info")).to_contain_text("11 cues")
    url="https://www.youtube.com/watch?v=abcdefghijk"
    page.route(url,lambda r:r.fulfill(content_type="text/html",body="<title>Fixture Film - YouTube</title>"))
    page.goto(url)
    box=open_box()
    expect(box.locator("#pickLocal")).to_be_visible()
    size=box.evaluate("async()=>{const {width,height}=await chrome.windows.getCurrent();return [width,height]}")
    print("Window",size,flush=True)
    assert size==[470,488]
    box.set_viewport_size({"width":450,"height":435})
    assert box.evaluate("document.documentElement.scrollWidth<=innerWidth && $('boxTools').getBoundingClientRect().bottom<innerHeight")
    box.screenshot(path=work/(kind+"-caption-box.png"))
    load(box)
    box.click("#align")
    for offset in (12,-7,None):
        box.set_input_files("#wave",dict(name="levels.wav",mimeType="audio/wav",buffer=audio if offset==12 else sound(offset)))
        box.click("#matchWave")
        if offset is None:
            expect(box.locator("#estimate")).to_contain_text("No clear match")
            expect(box.locator("#acceptDelay")).to_be_hidden()
        else:
            expect(box.locator("#estimate")).to_contain_text(str(offset*100)+" ms")
            box.click("#acceptDelay")
            expect(box.locator("#offset")).to_have_value(str(offset*100))
    box.click("#popCaptions")
    box.wait_for_function("()=>floating&&!floating.closed&&floating.document.querySelector('#show')")
    box.fill("#start","1.2")
    box.click("#show")
    assert box.evaluate("floating.document.querySelector('#caption').textContent==='Line 1'&&!linked")
    box.click("#stop")
    assert box.evaluate("!floating&&!raw&&!listening")
    box.close()
    print("PASS compact popup, floating SRT, +1200 / -700 ms, silence, clear",kind,flush=True)
    base="https://owned.example.invalid/"
    page.route(base+"audio.wav",lambda r:r.fulfill(content_type="audio/wav",body=audio))
    page.route(base+"switch",lambda r:r.fulfill(content_type="text/html",body="""<!doctype html>
      <title>Fixture Film</title><section style="position:relative;width:640px;height:360px">
      <video width="640" height="360" src="/demo.mp4" preload="auto"></video>
      <button style="position:absolute;bottom:0;right:0;width:50px;height:44px">Settings</button></section>"""))
    page.goto(base+"switch")
    page.wait_for_function('document.querySelector("video").readyState>0')
    page.evaluate("()=>{"+Path("adapters/handoff.mjs").read_text("utf8").replace("export function","function")+"""
      window.v=document.querySelector('video');
      window.nt=v.addTextTrack("subtitles","English","en");
      nt.addCue(new VTTCue(0,42,"Original"));nt.mode="showing";
      window.disposeSwitch=allowCaptionHandoff(v,()=>true);
      v.currentTime=2
    }""")
    page.wait_for_function("!v.seeking")
    assert page.evaluate("v.currentTime===2")
    panel=open_box()
    panel.check("#authorized");panel.check("#inlineBar");panel.click("#connect")
    expect(panel.locator("#state")).to_have_text("Paused")
    panel.set_input_files("#file",dict(name="swap.srt",mimeType="text/plain",buffer=srt.split("\n\n")[0].encode()))
    expect(panel.locator("#info")).to_contain_text("1 cues")
    panel.check("#swap")
    page.bring_to_front()
    page.wait_for_function("nt.mode==='hidden'")
    expect(panel.locator("#caption")).to_have_text("Line 1")
    page.keyboard.press("Alt+o")
    page.wait_for_function("nt.mode==='showing'")
    expect(panel.locator("#swap")).not_to_be_checked()
    panel.check("#swap")
    page.bring_to_front()
    page.wait_for_function("nt.mode==='hidden'")
    # Simulate a crashed controller by cutting the heartbeat without cleanup.
    panel.evaluate("generation++")
    page.wait_for_function("nt.mode==='showing'",timeout=2200)
    panel.close()
    print("PASS original restored on Alt+O and lost heartbeat",kind,flush=True)
    page.evaluate("()=>{disposeSwitch();nt.mode='disabled';v.src='/audio.wav'}")
    page.wait_for_function("v.readyState>0 && v.duration===45")
    panel=open_box()
    panel.check("#authorized");panel.click("#connect")
    expect(panel.locator("#state")).to_have_text("Paused")
    load(panel)
    panel.click("#alignment summary")
    page.evaluate("()=>v.play()")
    panel.click("#listen")
    page.bring_to_front()
    panel.wait_for_function("()=>!listening",timeout=51000)
    print("Audio",panel.locator("#estimate").text_content(),flush=True)
    expect(panel.locator("#acceptDelay")).to_be_visible()
    assert abs(panel.evaluate("proposed")-1200)<=200
    panel.click("#stop");page.evaluate("v.pause()");panel.close()
    print("PASS live authorized audio against SRT",kind,flush=True)

def layouts(page,ctx,cdp,ext,kind):
    """Real extension, custom authorized player. Do not use provider origins."""
    url="https://owned.example.invalid/layouts"
    page.route(url,lambda r:r.fulfill(content_type="text/html",body="""<!doctype html>
      <meta charset=utf-8><title>Layout test</title><style>
      body{margin:0;background:#13212a}section{position:relative;width:800px;height:450px}
      video{width:100%;height:100%}
      nav{display:flex;position:absolute;align-items:center;gap:3px;right:10px;background:#080f1d}
      button{display:block;width:44px;height:44px;border:0;background:transparent;font:22px system-ui;color:white}
      </style><section><video id=clip muted playsinline src="/demo.mp4"></video><nav></nav></section>"""))
    page.goto(url)
    page.wait_for_function('document.querySelector("video").readyState>0')
    page.evaluate("""async()=>{
       window.v=document.querySelector("video");
       await v.play();v.pause();v.currentTime=13;await new Promise(r=>v.onseeked=r);
       const track=v.addTextTrack("subtitles","Fixture","en");
       track.addCue(new VTTCue(12,15,"Original cue"));track.mode="hidden";
       window.clicks=0;
       window.reset=([pos,wrap,lang])=>{
         const bar=document.createElement("nav");
         bar.setAttribute("role","toolbar");bar.setAttribute("aria-controls","clip");
         bar.setAttribute("aria-orientation",pos==="side"?"vertical":"horizontal");
         const top=pos==="top"||pos==="side";
         bar.style[top?"top":"bottom"]="8px";
         if(pos==="side")bar.style.flexDirection="column";
         if(pos==="rtl")bar.dir="rtl";
         const settings='<button id="gear" aria-label="'+lang+'">⚙</button>';
         const controls=wrap==='bare'?settings:'<div id="wrap">'+settings+'<div hidden role="'+wrap+'"></div></div>';
         bar.innerHTML='<button aria-label="Volume">♫</button>'+controls+'<button aria-label="Fullscreen">⛶</button>';
         bar.querySelector('#gear').onclick=()=>clicks++;
         document.querySelector('nav').replaceWith(bar)
       };
       reset(["top","menu","Settings"])
    }""")
    def pixels():
        return page.screenshot(clip=dict(x=260,y=308,width=280,height=64))
    original=pixels()
    with ctx.expect_page(timeout=6500) as opened:activate(ctx,cdp,ext,page)
    panel=opened.value
    attempts=[]
    panel.route("https://**/*",lambda r:(attempts.append(1),r.abort()))
    panel.click("#quick")
    expect(panel.locator("#log")).to_contain_text('No catalog query')
    page.bring_to_front()
    dock=page.locator("nav > span")
    gear=page.locator("#gear")
    assert pixels()==original, "empty subtitle painted over video"
    step=0
    for layout in ["top","side","bottom","rtl"]:
        for wrap,lang in [("bare","Settings"),("menu","సెట్టింగ్స్"),("tooltip","الإعدادات")]:
            page.evaluate("args=>reset(args)",[layout,wrap,lang])
            expect(dock).to_have_count(1,timeout=2500)
            assert dock.evaluate("e=>['gear','wrap'].includes(e.nextElementSibling.id)")
            a,b=dock.bounding_box(),gear.bounding_box()
            if layout=="side":
                gap=b["y"]-a["y"]-a["height"]
                align=abs(b["x"]-a["x"])
            else:
                gap=(a["x"]-b["x"]-b["width"] if layout=="rtl" else b["x"]-a["x"]-a["width"])
                align=abs(b["y"]-a["y"])
            assert 0<=gap<=4 and align<1,(layout,wrap,a,b)
            gear.click()
            step+=1
            assert page.evaluate("clicks")==step
            dock.click()
            page.keyboard.press("Enter")
            expect(panel.locator("#caption")).to_have_text("Original cue")
            if wrap=="menu":
                for _ in range(10):
                    if pixels()!=original:break
                    page.wait_for_timeout(70)
                else:raise AssertionError("cue never painted")
            page.keyboard.press("Enter")
            expect(panel.locator("#caption")).to_have_text("")
            page.keyboard.press("Escape")
            assert page.evaluate("document.activeElement===document.querySelector('nav > span') && v.currentTime===13 && v.paused")
            if wrap=="menu":
                for _ in range(10):
                    if pixels()==original:break
                    page.wait_for_timeout(70)
                else:raise AssertionError("residual caption background")
                print("PASS pixel restoration",layout,flush=True)
                page.screenshot(path=work/(kind+"-rail-"+layout+".png"),clip=dict(x=0,y=0,width=800,height=450))
            print("PASS geometry",layout,wrap,"gap",gap,"px, original gear, CC and focus",flush=True)
    # Structural probes from public extension patterns, never provider pages.
    # Use one session so a stale dock cannot pass after a player redraw.
    page.evaluate("""()=>{
      window.shape=(name)=>{
       reset(["bottom","bare","unknown"]);
       const bar=document.querySelector("nav"), gear=bar.querySelector("#gear");
       bar.removeAttribute("aria-controls");gear.removeAttribute("aria-label");
       const full=bar.lastElementChild;
       switch(name){
        case "nested":
          bar.className="ytp-right-controls";bar.removeAttribute("role");
          gear.className="ytp-settings-button";
          const row=document.createElement("div");row.style.display="flex";
          row.style.gap="3px";row.className="ytp-right-controls-left";
          bar.insertBefore(row,full);row.append(gear);break;
        case "upper":
          bar.style.bottom="";bar.style.top="10px";bar.removeAttribute("role");
          bar.className="atvwebplayersdk-controls-container";
          gear.className="atvwebplayersdk-settings-button";
          full.className="atvwebplayersdk-fullscreen-button";break;
        case "picker":
          gear.dataset.uia="control-audio-subtitle";break;
        case "tooltip":
          gear.dataset.tooltipText="Settings · 1080p HD";break;
        case "duplicate":
          gear.dataset.testid="settings-button";
          const clone=gear.cloneNode(true);clone.id="mobile";
          const holder=document.createElement("div");holder.style.opacity="0";
          holder.append(clone);bar.append(holder);break;
        case "svg":
          gear.innerHTML='<svg width="20" height="20"><title>Settings</title><text>t</text></svg>';break;
       }
      }
    }""")
    for shape in ("nested","upper","picker","tooltip","svg","duplicate"):
        page.evaluate("name=>shape(name)",shape)
        adjacent=page.locator("nav span:has(+ #gear)")
        expect(adjacent).to_have_count(1,timeout=3000)
        expect(page.locator("nav span")).to_have_count(1)
        a,b=adjacent.bounding_box(),gear.bounding_box()
        gap=b["x"]-a["x"]-a["width"]
        assert 0<=gap<=4 and abs(b["y"]-a["y"])<1,(shape,a,b)
        gear.click()
        step+=1
        assert page.evaluate("clicks")==step
        if shape=="upper":
            page.evaluate("document.querySelector('nav').lastElementChild.className=''")
            expect(adjacent).to_have_count(0,timeout=3000)
        if shape=="picker":
            page.evaluate("""()=>{const gear=document.createElement("button");
              gear.id="preferred";gear.setAttribute("aria-label","Settings");
              document.querySelector("nav").append(gear)}""")
            expect(page.locator("nav span:has(+ #preferred)")).to_have_count(1)
        if shape=="duplicate":
            page.evaluate("document.querySelector('#mobile').parentElement.style.opacity='1'")
            expect(page.locator("nav span")).to_have_count(0,timeout=3000)
            page.evaluate("document.querySelector('#gear').style.opacity='0'")
            expect(page.locator("nav span:has(+ div > #mobile)")).to_have_count(1,timeout=3000)
        print("PASS control row",kind,shape,"gap",gap,"px",flush=True)
    page.evaluate("reset(['top','menu','Settings'])")
    expect(dock).to_have_count(1)
    page.evaluate("document.querySelector('nav').setAttribute('aria-controls','other')")
    expect(dock).to_have_count(0)
    page.evaluate("reset(['side','menu','Settings']);document.querySelector('nav').removeAttribute('aria-controls')")
    page.wait_for_timeout(1050)
    expect(dock).to_have_count(0)
    page.evaluate("reset(['bottom','menu','Settings']);document.querySelector('#wrap').setAttribute('role','menu')")
    page.wait_for_timeout(1050)
    expect(dock).to_have_count(0)
    expect(page.locator("#wrap span")).to_have_count(0)
    page.evaluate("reset(['top','tooltip','Settings'])")
    expect(dock).to_have_count(1)
    panel.click("#stop")
    expect(dock).to_have_count(0)
    assert not attempts and page.evaluate("clicks===18 && v.paused && v.currentTime===13 && v.textTracks[0].mode==='hidden'")
    print("PASS wrong toolbar, unrelated header, nested menu, restoration and no requests",flush=True)
    panel.close()

def menus(page,ctx,cdp,ext,kind):
    import comtypes.client, win32gui, win32process
    comtypes.client.GetModule('UIAutomationCore.dll')
    from comtypes.gen import UIAutomationClient as ui
    api=comtypes.client.CreateObject(ui.CUIAutomation,interface=ui.IUIAutomation)
    pid=next(e['id'] for e in cdp.send('SystemInfo.getProcessInfo')['processInfo'] if e['type']=='browser')
    page.unroute('**/*',serve)
    def fixture(route):
        if route.request.resource_type=='document':
            route.fulfill(content_type='text/html',body='<title>Fixture Film (2020)</title><video width=540 height=320 muted controls src="/demo.mp4"></video>')
        elif urlsplit(route.request.url).path=='/demo.mp4':
            route.fulfill(content_type='video/mp4',body=assets['demo.mp4'])
        else:route.abort()
    page.route('**/*',fixture)
    def find(label):
        windows=[]
        def collect(h,_):
            if win32process.GetWindowThreadProcessId(h)[1]==pid and win32gui.IsWindowVisible(h):
                windows.append(h)
            return True
        win32gui.EnumWindows(collect,None)
        cond=api.CreatePropertyCondition(ui.UIA_NamePropertyId,label)
        for h in windows:
            root=api.ElementFromHandle(h)
            item=root.FindFirst(ui.TreeScope_Descendants,cond)
            if item and item.CurrentProcessId==pid:return item
    for host,path,brand,_ in CASES:
        page.goto('https://'+host+path,wait_until='load')
        page.bring_to_front()
        page.wait_for_function('document.hasFocus() && document.querySelector("video").readyState>0',timeout=5000)
        label='Open NoSpoil for '+brand
        for attempt in range(2):
            page.bring_to_front()
            page.wait_for_timeout(350)
            page.mouse.click(215,160,button='right')
            for _ in range(12):
                page.wait_for_timeout(180)
                item=find(label)
                if item:break
            if item:break
            page.keyboard.press('Escape')
            print('Menu not visible on attempt',attempt+1,host,flush=True)
        if not item:
            page.keyboard.press('Escape')
            raise AssertionError('native menu missing '+brand)
        assert item.CurrentControlType==ui.UIA_MenuItemControlTypeId
        print('native item',kind,brand,flush=True)
        with ctx.expect_page(timeout=7500) as opened:
            item.GetCurrentPattern(ui.UIA_InvokePatternId).QueryInterface(ui.IUIAutomationInvokePattern).Invoke()
        panel=opened.value
        expect(panel.locator('#quick')).to_have_text('Search by tab title')
        expect(panel.locator('#quickStatus')).to_contain_text(brand)
        assert panel.evaluate("!linked&&!tabSelection&&!$('query').value") and page.locator('video').count()==1
        panel.close()
        print('PASS',kind,host,brand,'native context menu opened title-only controller, no automatic sharing',flush=True)

def test(pw,exe,kind):
  with tempfile.TemporaryDirectory() as d:
    folder=Path(d)/'addon'
    with zipfile.ZipFile(package) as z:
        z.extractall(folder)
        assert all((folder/f).read_bytes()==z.read(f) for f in z.namelist())
    config=json.loads((folder/'manifest.json').read_bytes())
    assert not config.get('content_scripts') and not config.get('host_permissions') and config['permissions']==['activeTab','scripting','contextMenus']
    ctx=pw.chromium.launch_persistent_context(Path(d)/'profile',headless='--menus' not in sys.argv and '--headed' not in sys.argv,executable_path=exe,no_viewport='--box' in sys.argv,
        ignore_default_args=['--disable-extensions'] if '--removal' in sys.argv else [],
        args=['--enable-unsafe-extension-debugging',*(['--force-renderer-accessibility'] if '--menus' in sys.argv else []),*([f'--disable-extensions-except={folder}',f'--load-extension={folder}'] if '--removal' not in sys.argv else []),'--disable-background-networking','--mute-audio'])
    try:
        page=ctx.pages[0]
        page.set_default_timeout(6500)
        page.route('**/*',serve)
        cdp=ctx.browser.new_browser_cdp_session()
        if '--removal' in sys.argv:
            loaded=cdp.send('Extensions.loadUnpacked',dict(path=str(folder)))
        if not ctx.service_workers:ctx.wait_for_event('serviceworker',timeout=5000)
        worker=ctx.service_workers[0]
        for _ in range(40):
            if worker.evaluate("chrome.action.onClicked.hasListeners()"):break
            page.wait_for_timeout(100)
        else:raise AssertionError("toolbar not ready")
        ext=next(e for e in cdp.send('Extensions.getExtensions')['extensions'] if e['name']=='NoSpoil Companion')
        print(kind,ctx.browser.version,hashlib.sha256(package.read_bytes()).hexdigest(),flush=True)
        if '--removal' in sys.argv:
            assert ext['id']==loaded['id']
            removal(page,ctx,cdp,ext,kind)
            return
        if '--clocks' in sys.argv:
            from clock_fixture import services
            services(page,ctx,cdp,ext,kind,activate)
            return
        if '--box' in sys.argv:
            caption_box(page,ctx,cdp,ext,kind)
            return
        if '--layouts' in sys.argv:
            layouts(page,ctx,cdp,ext,kind)
            return
        if '--menus' in sys.argv:
            menus(page,ctx,cdp,ext,kind)
            return
        if '--review' in sys.argv:
            review_test(page,ctx,cdp,ext,kind)
            return
        if '--access' in sys.argv:
            access(page,ctx,cdp,ext,kind)
            return
        if '--pipeline' in sys.argv:
            pipeline(page,ctx,cdp,ext,kind)
            return
        for name in ([] if '--mini' in sys.argv else ['artplayer','dplayer','xgplayer'] if '--libraries' in sys.argv else sys.argv[2:] if "--only" in sys.argv else players):
            page.goto('https://owned.example.invalid/'+name)
            page.wait_for_function('window.failed||window.done&&v.readyState>=1')
            assert not page.evaluate('window.failed'),page.evaluate('window.failed')
            page.evaluate("""async()=>{
              await v.play();v.pause();v.currentTime=13;
              await new Promise(r=>v.onseeked=r);
              window.nt=v.addTextTrack('subtitles','Fixture','en');
              nt.addCue(new VTTCue(12,15,'First line.'));nt.mode='hidden'
            }""")
            assert page.evaluate('v.currentTime===13'),page.evaluate('[v.currentTime,v.seekable.length]')
            page.mouse.move(440,420)
            with ctx.expect_page(timeout=5000) as opened:activate(ctx,cdp,ext,page)
            panel=opened.value
            panel.set_default_timeout(5000)
            panel.wait_for_load_state()
            assert panel.url.startswith('chrome-extension://'+ext['id']+'/companion.html?tab=')
            calls=[]
            # Vidstack takes ownership of native track mode and disables this
            # injected fixture. Never force it back on to make the test pass.
            mode=page.evaluate('nt.mode')
            def fixture_lookup(route):
                url=route.request.url
                calls.append(url)
                if name=='vidstack' and '/v1/by-title?' in url:
                    return route.fulfill(json=dict(title=dict(name='Fixture Film'),subtitles=dict(items=[
                      dict(language='en',format='srt',bytes=99,cues=2,duration_s=119,download_url='https://api.thesubtitledb.org/get/fixture')])))
                if name=='vidstack' and '/get/fixture' in url:
                    return route.fulfill(body='1\n00:00:12,000 --> 00:00:15,000\nFirst line.\n\n2\n00:01:56,000 --> 00:01:59,000\nFinal line.\n')
                return route.abort()
            panel.route('https://**/*',fixture_lookup)
            panel.click('#quick')
            expect(panel.locator('#query')).to_have_value('Fixture Film')
            if name=='vidstack':
                assert mode=='disabled'
                expect(panel.locator('#log')).to_contain_text('Automatically loaded')
                assert any('/get/fixture' in s for s in calls)
            else:
                assert mode=='hidden'
                expect(panel.locator('#log')).to_contain_text('No catalog query')
                assert not calls,calls
            panel.click('#show')
            page.wait_for_timeout(340)
            print("readout",panel.evaluate("[$('info').textContent,$('state').textContent,$('time').textContent,$('notice').textContent,visible,native]"), page.evaluate("[v.currentTime,v.duration,nt.mode]"),flush=True)
            expect(panel.locator('#caption')).to_have_text('First line.',timeout=1500)
            activate(ctx,cdp,ext,page)
            page.wait_for_timeout(600)
            assert len(ctx.pages)==2
            page.bring_to_front()
            page.mouse.move(410,430)
            page.wait_for_timeout(450)
            anchors={'vidstack':'media-menu','mediachrome':'media-settings-menu-button','plyr':'[data-plyr=settings]','videojs':'.vjs-picture-in-picture-control','shaka':'.shaka-overflow-menu-button','artplayer':'.art-control-setting','dplayer':'.dplayer-setting','xgplayer':'xg-icon.xgplayer-fullscreen'}
            dock=page.locator('span:has(+ '+anchors[name]+')').filter(visible=True)
            expect(dock).to_have_count(1)
            if name in ('artplayer','dplayer','xgplayer'):
                def adjacent():
                    measured=dock.evaluate("""el=>{
                      const a=el.getBoundingClientRect(),b=el.nextElementSibling.getBoundingClientRect();
                      return [Math.min(Math.abs(a.right-b.left),Math.abs(b.right-a.left)),
                              Math.abs((a.top+a.bottom-b.top-b.bottom)/2)]
                    }""")
                    assert measured[0]<=22 and measured[1]<=5,measured
                    return measured
                print("Native pixel gaps",kind,name,adjacent(),flush=True)
            if name=='vidstack':
                gear=page.locator('media-menu-button[aria-label="Settings"]').filter(visible=True)
                assert dock.evaluate("d=>!!d.nextElementSibling.querySelector('media-menu-button[aria-label=Settings]')")
                gear.click()
                expect(gear).to_have_attribute('aria-expanded','true')
                gear.click()
                expect(gear).to_have_attribute('aria-expanded','false')
            assert dock.evaluate("d=>d.style.pointerEvents==='auto'&&d.getBoundingClientRect().width>=30")
            ax=ctx.new_cdp_session(page)
            def named(label):
                return [n for n in ax.send('Accessibility.getFullAXTree')['nodes']
                    if n.get('role',{}).get('value')=='button' and n.get('name',{}).get('value')==label]
            assert len(named('NoSpoil subtitles'))==1
            dock.click()
            page.wait_for_timeout(220)
            assert named('Hide NoSpoil captions')
            page.keyboard.press('Enter')
            expect(panel.locator('#caption')).to_have_text('')
            page.keyboard.press('Enter')
            expect(panel.locator('#caption')).to_have_text('First line.')
            page.keyboard.press('Escape')
            page.wait_for_timeout(250)
            assert not named('Hide NoSpoil captions')
            print('PASS',name,'one adjacent button, accessible name, toggle twice, Escape',flush=True)
            page.screenshot(path=work/(kind+'-'+name+'.png'),clip=dict(x=0,y=0,width=800,height=450))
            if name=='plyr':
                gear=page.locator('.plyr__menu > button[data-plyr=settings]')
                gear.click()
                expect(gear).to_have_attribute('aria-expanded','true')
                expect(dock).to_have_count(1)
                gear.click()
                expect(gear).to_have_attribute('aria-expanded','false')
                print('PASS native settings menu',kind,name,flush=True)
            if name in ('artplayer','dplayer'):
                gear=page.locator('.art-control-setting' if name=='artplayer' else '.dplayer-setting-icon')
                active=page.locator('.art-setting-show' if name=='artplayer' else '.dplayer-setting-box-open')
                expect(active).to_have_count(0)
                gear.click()
                expect(active).to_have_count(1)
                page.mouse.click(350,390)
                expect(active).to_have_count(0)
                if page.evaluate('!v.paused'):page.evaluate('v.pause()')
                print('PASS native settings menu',kind,name,flush=True)
            if name=='xgplayer':
                page.locator('.xgplayer-fullscreen').click()
                page.wait_for_function("!!document.fullscreenElement")
                print('PASS native fullscreen control',kind,name,flush=True)
            else:
                page.evaluate("document.querySelector('section').requestFullscreen()")
            page.mouse.move(700,690)
            page.wait_for_timeout(450)
            print("fullscreen",page.evaluate("sel=>[v,document.fullscreenElement,document.querySelector(sel)].map(b=>JSON.stringify(b?.getBoundingClientRect()))",anchors[name]),flush=True)
            expect(dock).to_have_count(1)
            assert page.evaluate("!!document.fullscreenElement")
            if name in ('artplayer','dplayer','xgplayer'):
                print("Fullscreen pixel gaps",kind,name,adjacent(),flush=True)
            page.evaluate("document.exitFullscreen()")
            page.evaluate("v.currentTime=16")
            expect(panel.locator('#caption')).to_have_text('')
            panel.click('#stop')
            expect(dock).to_have_count(0)
            expect(panel.locator('#query')).to_have_value('')
            assert page.evaluate("expected=>v.currentTime===16&&nt.mode===expected&&v.paused",mode)
            panel.close()
            print('PASS',name,'fixture SRT after disabled track' if calls else 'native-first, no network','duplicate action, seek and detach',flush=True)

        if '--only' in sys.argv or '--libraries' in sys.argv:return
        # Browser-supplied title only. Intercept the fictional sites before any network.
        page.unroute('**/*',serve)
        hosts=[case[0] for case in CASES]
        fixtures=[case[3] for case in CASES]
        def fake_site(route):
            if route.request.resource_type=='document':
                route.fulfill(content_type='text/html',body='<title>'+fixtures[hosts.index(urlsplit(route.request.url).hostname)]+'</title><video></video>')
            else:route.abort()
        page.route('**/*',fake_site)
        if '--mini' in sys.argv:
            # Open the real controller before any user action grants access.
            # A toolbar action must recover in place without a catalog lookup.
            page.goto('https://www.primevideo.com/watch/grant-fixture')
            page.bring_to_front()
            with ctx.expect_page(timeout=6000) as opened:
                worker.evaluate("""async()=>{
                 const [tab]=await chrome.tabs.query({active:true,lastFocusedWindow:true});
                 if(!tab||tab.url)throw Error("expected ungranted tab");
                 await openCompanion(tab)
                }""")
            client=opened.value
            client.wait_for_load_state()
            requests=[]
            client.route('https://**/*',lambda r:(requests.append(1),r.abort()))
            expect(client.locator("#notice")).to_contain_text("Tab access unavailable")
            assert client.locator('#quickPanel').is_hidden()
            activate(ctx,cdp,ext,page)
            expect(client.locator("#quick")).to_have_text("Search by tab title")
            expect(client.locator("#quickStatus")).to_contain_text("Prime Video")
            expect(client.locator("#notice")).to_contain_text("Tab access restored")
            assert not requests and len(ctx.pages)==2 and client.evaluate("!linked&&!tabSelection&&!$('query').value")
            client.close()
            print("PASS temporary grant loss and toolbar reactivation without lookup",flush=True)
        for host,path,brand,_ in CASES:
            page.goto('https://'+host+path+'#private-canary')
            with ctx.expect_page(timeout=6000) as opened:activate(ctx,cdp,ext,page)
            client=opened.value
            client.set_default_timeout(6000)
            client.wait_for_load_state()
            calls=[]
            def catalog(route):
                url=route.request.url
                calls.append(url)
                if '/v1/by-title?' in url:
                    route.fulfill(json=dict(title=dict(name='Fixture Film',year=2020),subtitles=dict(items=[
                     dict(language='en',format='srt',bytes=350,cues=5,duration_s=35,download_url='https://api.thesubtitledb.org/get/good4')])))
                elif '/get/good4' in url:
                    route.fulfill(body='1\n00:00:00,000 --> 00:00:20,000\nTest line.\n\n2\n00:00:21,500 --> 00:00:25,000\nఇప్పుడు మనం ఇంటికి వెళ్దాం.\n\n3\n00:00:26,000 --> 00:00:28,000\n一起回家吧。\n\n4\n00:00:29,000 --> 00:00:31,000\nWait right here please.\n\n5\n00:00:32,000 --> 00:00:35,000\nWait right here now.\n')
                else:route.fulfill(status=503)
            client.route('https://**/*',catalog)
            expect(client.locator('#quick')).to_have_text('Search by tab title')
            assert not calls and not client.locator('#query').input_value()
            client.evaluate("""()=>{window.nScript=0;const run=chrome.scripting.executeScript;
                chrome.scripting.executeScript=(...args)=>{nScript++;return run.apply(chrome.scripting,args)}}""")
            mini='--mini' in sys.argv
            client.click('#mini' if mini else '#quick')
            expect(client.locator('#log')).to_contain_text('Automatically loaded')
            expect(client.locator('#query')).to_have_value('Fixture Film 2020')
            assert calls and all(host not in x and 'private-canary' not in x for x in calls)
            assert client.evaluate('!linked&&!nScript')
            if mini:
                expect(client.locator('#scanState')).to_contain_text('Local check complete')
                assert client.evaluate("!!floating&&!floating.closed")
                assert client.evaluate("floating.document.querySelector('strong').textContent")=='NoSpoil · '+brand
                assert client.evaluate("""()=>{
                 const f=id=>floating.document.getElementById(id);
                 const seek=t=>{f('position').value=t;f('sync').requestSubmit()};
                 seek('1:23:45');if(clock!==5025)return false;
                 seek('0:09');if(clock!==9)return false;
                 f('show').click();f('play').click();f('plus').click();
                 f('speed').value='1.5';f('speed').onchange();
                 return base.rate===1.5&&$('offset').value==='500'&&f('caption').textContent==='Test line.'
                }""")
                child=next(p for p in ctx.pages if p!=page and p!=client)
                child.set_viewport_size(dict(width=468,height=264))
                child.wait_for_timeout(160)
                assert child.evaluate('document.body.scrollHeight<=innerHeight&&document.documentElement.scrollWidth<=innerWidth')
                expect(child.locator('#caption')).to_have_text('Test line.')
                child.screenshot(path=work/(kind+'-mini-'+host+'.png'))
                if host==hosts[0]:
                    child.screenshot(path=work/(kind+'-mini.png'))
                    child.locator('#play').click()
                    assert client.evaluate('base===null')
                    child.locator('#position').fill('0:05')
                    child.get_by_text('Set time',exact=True).click()
                    assert client.evaluate('clock===5')
                    child.locator('#show').click()
                    expect(client.locator('#caption')).to_be_empty()
                    child.locator('#show').click()
                    expect(client.locator('#caption')).to_have_text('Test line.')
                before=len(calls)
                for words,at in [('మనం ఇంటికి వెళ్దాం',21.5),('一起回家',26),('TEST LINE',0)]:
                    child.click('#byLine')
                    child.fill('#heard',words)
                    child.press('#heard','Enter')
                    expect(child.locator('#syncNote')).to_contain_text('At line start')
                    assert client.evaluate('base===null&&!visible&&Number($("offset").value)===0&&clock===Number($("start").value)&&!nScript')
                    assert client.evaluate('clock')==at
                    expect(child.locator('#caption')).to_be_empty()
                    expect(child.locator('#heard')).to_have_value('')
                child.click('#byLine')
                for words in ['Wait right here','right here','line','No match here']:
                    child.fill('#heard',words)
                    child.click('#matchLine')
                    expect(child.locator('#syncNote')).to_contain_text('No unique match')
                    expect(child.locator('#heard')).to_have_value('')
                    assert client.evaluate('clock===0&&!visible&&!nScript')
                assert before==len(calls)
                child.click('#backTime')
                child.click('#show')
                print('PASS mini',host,'label, timing, speed, offset, CC, scan',flush=True)
            else:
                client.click('#show');client.click('#play')
            expect(client.locator('#caption')).to_have_text('Test line.')
            page.evaluate("document.title='Another Episode'")
            expect(client.locator('#info')).to_have_text('No track loaded.')
            expect(client.locator('#query')).to_have_value('')
            expect(client.locator('#caption')).to_be_empty()
            assert client.evaluate('!nScript&&!reviewFlags&&!floating')
            client.close()
            print('PASS intercepted',host,'activeTab title, zero script calls, automatic test SRT, reset',flush=True)
        if '--live' in sys.argv:
            # Network requests to catalogs only. Site has a controlled public title.
            page.unroute('**/*',fake_site)
            page.route('**/*',lambda r:r.fulfill(content_type='text/html',body='<title>Sintel (2010)</title>'))
            page.goto('https://owned.example.invalid/public-title')
            with ctx.expect_page(timeout=6000) as opened:activate(ctx,cdp,ext,page)
            client=opened.value
            client.wait_for_load_state()
            client.check('#auto');client.click('#tabTitle')
            expect(client.locator('#log')).to_contain_text('Automatically loaded',timeout=46000)
            expect(client.locator('#info')).to_contain_text('cues')
            with client.expect_download() as dl:client.click('#save')
            data=dl.value.path().read_bytes()
            assert b'-->' in data
            print('PASS live public catalog',client.locator('#info').text_content(),len(data),'bytes',hashlib.sha256(data).hexdigest(),flush=True)
            client.close()
    finally:ctx.close()
with sync_playwright() as pw:
    test(pw,Path(os.environ['LOCALAPPDATA'])/'ms-playwright/chromium-1248/chrome-win64/chrome.exe','chromium')
    if '--first' not in sys.argv and '--only' not in sys.argv:test(pw,Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),'edge')
