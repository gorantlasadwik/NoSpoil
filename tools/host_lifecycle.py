"""Run in a disposable Selenium Chrome profile. No user profile or player credentials."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib, json, os, subprocess, sys, zipfile
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

old = Path(sys.argv[1]).resolve()
new = Path(sys.argv[2] if len(sys.argv)>2 else 'build').resolve()
os.environ['SE_AVOID_STATS']='true'
cache=Path('research/lab/selenium')
if cache.exists():os.environ['SE_CACHE_PATH']=str(cache.absolute())
options=webdriver.ChromeOptions()
options.enable_bidi=True
options.enable_webextensions=True
for arg in ['--headless','--mute-audio','--disable-background-networking','--autoplay-policy=no-user-gesture-required']:
    options.add_argument(arg)

def extract(base,version,kind,folder):
    archive=base/f'NoSpoil-{kind}-{version}.zip'
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and all(Path(n).name==n for n in z.namelist())
        z.extractall(folder)
    print('package',archive.name,hashlib.sha256(archive.read_bytes()).hexdigest(),flush=True)

def host_active(d):
    return d.execute_script("""
        const v=document.querySelector("video");
        return !!v && v.controls && v.readyState>=2 && !v.seeking &&
        v.textTracks.length===1 && v.textTracks[0]===window.sourceTrack &&
        sourceTrack.mode==='showing' && sourceTrack.activeCues.length===1 &&
        sourceTrack.activeCues[0].text==='Original';
    """)

def check_host(d, wait):
    wait.until(host_active)
    d.execute_script("window.video.currentTime=12.5")
    wait.until(lambda d:host_active(d) and d.execute_script('return video.currentTime===12.5'))
    d.execute_script("video.playbackRate=1.25; video.play()")
    wait.until(lambda d:d.execute_script("return video.currentTime>12.8"))
    d.execute_script("video.pause()")
    assert host_active(d)
    assert not d.execute_script("return window.hostChanges"),'player mutated'

def test_extension(d, wait, folder, kind, version):
    manifest=json.loads((folder/'manifest.json').read_bytes())
    assert manifest['version']==version and not any(k in manifest for k in ('content_scripts','host_permissions'))
    host=d.current_window_handle
    install=getattr(d,'install_web_extension',None)
    token=install(str(folder)) if install else d.webextension.install(path=str(folder))
    eid=token['extension'] if isinstance(token,dict) else token
    try:
        d.switch_to.new_window('tab')
        filename='index.html' if kind=='extension' else 'companion.html'
        d.get('chrome-extension://'+eid+'/'+filename)
        assert d.execute_script("return chrome.runtime.getManifest().version") == version
        get=lambda name:d.find_element(By.ID,name)
        if kind=='extension':
            get('track').send_keys(str(Path('fixtures/witness.srt').resolve()))
            wait.until(lambda d:'1 cues' in get('trackState').text)
            assert not get('desk').is_displayed()
            if version in ('0.7.0','0.8.0'):
                large=folder.parent/'worker.srt'
                def stamp(t):return f'00:{t//60:02d}:{t%60:02d},000'
                lines=['Filler.']*200+['Who was it?', 'It was my mother.']
                large.write_text(''.join(f'{i+1}\n{stamp(i)} --> {stamp(i+1)}\n{line}\n\n' for i,line in enumerate(lines)),encoding='utf8')
                d.execute_script("document.querySelector('#track').value=''")
                get('track').send_keys(str(large))
                wait.until(lambda d:'202 cues' in get('trackState').text)
                get('edit').click()
                d.find_element(By.CSS_SELECTOR,'button[value=ok]').click()
                wait.until(lambda d:'1 review flag' in get('dialogueStatus').text)
                get('nextDialogue').click()
                assert get('list').get_attribute('value')=='202' and not get('mark').get_attribute('value')
                get('view').click()
                assert get('dialogueStatus').get_attribute('textContent')==''
                print('PASS local MV3 worker on 202 cues, no automatic mark, editor reset')

        else:
            get('start').send_keys('13')
            d.execute_script("const s=document.querySelector('#start');s.value='13';s.dispatchEvent(new Event('input'))")
            get('file').send_keys(str(Path('fixtures/expected.srt').resolve()))
            wait.until(lambda d:'2 cues' in get('info').text)
            get('show').click()
            wait.until(lambda d:'witness' in get('caption').text)
            assert d.execute_script("return !chrome.runtime.getManifest().content_scripts")
    finally:
        d.switch_to.window(host)
        if install:d.uninstall_web_extension(eid)
        else:d.webextension.uninstall(eid)
    wait.until(lambda d:not any(t.get('url','').startswith('chrome-extension://'+eid+'/')
        for t in d.execute_cdp_cmd('Target.getTargets',{})['targetInfos']))
    check_host(d,wait)
    print('PASS',kind,version,'loaded, removed during cue, no extension targets, original track, seek and playback intact',flush=True)
    return eid

with TemporaryDirectory() as tmp, webdriver.Chrome(options=options) as d:
    print('Chrome',d.capabilities['browserVersion'],flush=True)
    root=Path(tmp)
    source=root/'source.mp4'
    import imageio_ffmpeg
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-f','lavfi','-i',
        'color=c=navy:size=320x180:rate=25:duration=20','-c:v','libx264','-pix_fmt','yuv420p',str(source)],check=True)
    d.get('data:text/html,<input type=file><video muted controls></video>')
    d.find_element(By.TAG_NAME,'input').send_keys(str(source))
    d.execute_script("""
        const v=window.video=document.querySelector("video");
        v.onloadedmetadata=()=>{v.currentTime=13};
        v.src=URL.createObjectURL(document.querySelector("input").files[0]);
        const t=window.sourceTrack=v.addTextTrack('subtitles','Original','en');
        t.addCue(new VTTCue(12,17.2,'Original'));
        t.mode='showing';
        window.hostChanges=0;
        new MutationObserver(records=>window.hostChanges+=records.length)
            .observe(document.body,{childList:true,attributes:true,subtree:true});
    """)
    wait=WebDriverWait(d,15)
    wait.until(host_active)
    for kind in ['extension','companion']:
        ids=set()
        for base,version in [(old,'0.7.0'),(new,'0.8.0'),(old,'0.7.0')]:
            folder=root/kind
            with TemporaryDirectory(dir=root) as temp:
                extract(base,version,kind,Path(temp))
                Path(temp).rename(folder)
                try:ids.add(test_extension(d,wait,folder,kind,version))
                finally:folder.rename(temp)
        assert len(ids)==1,ids
        print('PASS same extension ID across clean install, replacement and revert',kind)
