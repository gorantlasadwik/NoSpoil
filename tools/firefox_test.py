"""Firefox local viewer smoke test with a temporary WebDriver profile."""
import os
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchWindowException
os.environ['SE_CACHE_PATH']=str(Path('research/lab/selenium').absolute())
os.environ['SE_AVOID_STATS']='true'
options=webdriver.FirefoxOptions()
options.add_argument('-headless')
options.set_preference('browser.startup.page',0)
options.set_preference('browser.startup.homepage','about:blank')
options.set_preference('browser.aboutwelcome.enabled',False)
options.set_preference('media.volume_scale','0')
options.set_preference('network.proxy.type',1)
options.set_preference('network.proxy.http','127.0.0.1')
options.set_preference('network.proxy.http_port',1)
options.set_preference('network.proxy.ssl','127.0.0.1')
options.set_preference('network.proxy.ssl_port',1)
with webdriver.Firefox(options=options) as driver:
    print('Firefox',driver.capabilities['browserVersion'])
    wait=WebDriverWait(driver,12)
    def open_local(d):
        for handle in d.window_handles:
            try:
                d.switch_to.window(handle)
                d.get(Path('build/desktop/index.html').absolute().as_uri())
                return 'NoSpoil' in d.title
            except NoSuchWindowException:
                continue
        return False
    wait.until(open_local)
    get=lambda key:driver.find_element(By.ID,key)
    get('media').send_keys(str(Path('research/lab/demo.mp4').absolute()))
    wait=WebDriverWait(driver,12)
    wait.until(lambda d:d.execute_script("return document.querySelector('video').readyState>=2"))
    get('track').send_keys(str(Path('research/lab/demo.srt').absolute()))
    wait.until(lambda d:'4 cues' in get('trackState').text)
    driver.execute_script("document.querySelector('video').currentTime=13")
    wait.until(lambda d:'my sister' in get('captions').text)
    print('PASS local original and seek')
    get('edit').click()
    driver.find_element(By.CSS_SELECTOR,'button[value=ok]').click()
    from selenium.webdriver.support.ui import Select
    Select(get('list')).select_by_value('2')
    get('mark').send_keys("15.100")
    wait.until(lambda d:get('approve').is_enabled())
    get('approve').click()
    get('view').click()
    driver.find_element(By.CSS_SELECTOR,'input[value=approved]').click()
    wait.until(lambda d:get('captions').text.strip()=='The only witness was')
    driver.execute_script("document.querySelector('video').currentTime=15.3")
    wait.until(lambda d:get('captions').text.strip()=='my sister.')
    get('restore').click()
    wait.until(lambda d:'witness was my sister' in get('captions').text)
    print('PASS Firefox manual split, seek and restore')

