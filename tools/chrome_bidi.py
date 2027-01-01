"""Use Selenium's temporary WebExtension installation API in a fresh Chrome test profile."""
from pathlib import Path
import os,json,selenium
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
os.environ['SE_CACHE_PATH']=str(Path('research/lab/selenium').absolute())
os.environ['SE_AVOID_STATS']='true'
folder=Path('build/extension').absolute()
manifest=json.loads((folder/'manifest.json').read_bytes())
assert not set(manifest)&{'optional_permissions','permissions','content_scripts','host_permissions','background'}
o=webdriver.ChromeOptions()
o.enable_bidi=True
o.enable_webextensions=True
o.add_argument('--headless')
o.add_argument('--mute-audio')
o.add_argument('--disable-background-networking')
print('selenium',selenium.__version__,flush=True)
with webdriver.Chrome(options=o) as d:
    print('browser',d.capabilities['browserName'],d.capabilities['browserVersion'],flush=True)
    modern=hasattr(d,'install_web_extension')
    token=d.install_web_extension(str(folder)) if modern else d.webextension.install(path=str(folder))
    eid=token['extension'] if isinstance(token,dict) else token
    print('temporary install',bool(eid),flush=True)
    try:
        d.get('chrome-extension://'+eid+'/index.html')
        get=lambda i:d.find_element(By.ID,i)
        get('track').send_keys(str(Path('fixtures/witness.srt').absolute()))
        wait=WebDriverWait(d,10)
        wait.until(lambda x:'1 cues' in get('trackState').text)
        assert 'sister' not in d.find_element(By.TAG_NAME,'body').text
        get('edit').click();d.find_element(By.CSS_SELECTOR,'button[value=ok]').click()
        wait.until(lambda x:get('mark').is_displayed())
        get('mark').send_keys('15.100')
        wait.until(lambda x:get('approve').is_enabled())
        get('approve').click()
        wait.until(lambda x:get('undo').is_enabled())
        get('view').click()
        wait.until(lambda x:not get('desk').is_displayed())
        assert 'sister' not in d.find_element(By.TAG_NAME,'body').text
        print('PASS local extension Wasm, approval and viewer exclusion with zero site grants')
        d.switch_to.new_window('tab')
        d.get('data:text/html,<input type=file><video controls muted></video>')
        d.find_element(By.TAG_NAME,'input').send_keys(str(Path('research/lab/demo.mp4').absolute()))
        d.execute_script("""
            const v=window.player=document.querySelector('video');
            v.onloadedmetadata=()=>{v.currentTime=13};
            v.src=URL.createObjectURL(document.querySelector('input').files[0]);
            const t=window.original=v.addTextTrack('subtitles','Original','en');
            t.addCue(new VTTCue(12,17.2,'Private test caption'));
            t.mode='showing';
        """)
        def active(driver):
            return driver.execute_script("""
              return player.controls && player.readyState>=2 && !player.seeking &&
                player.textTracks.length===1 && original.mode==='showing' &&
                original.activeCues.length===1 && original.activeCues[0].text==='Private test caption'
            """)
        wait.until(active)
    finally:
        if modern:d.uninstall_web_extension(eid)
        else:d.webextension.uninstall(eid)
        print('temporary removal succeeded')
    assert active(d)
    d.execute_script('player.playbackRate=1.25;player.play()')
    wait.until(lambda driver:driver.execute_script('return player.currentTime>13.25'))
    assert active(d)
    d.execute_script('player.pause();player.currentTime=12.25')
    wait.until(active)
    print('PASS native track and controls through extension removal mid-cue, playback and backward seek')
