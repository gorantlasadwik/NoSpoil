"""Local temporary add-on lifecycle in a fresh Firefox profile."""
from pathlib import Path
import json,tempfile,os,zipfile
from selenium import webdriver
os.environ['SE_CACHE_PATH']=str(Path('research/lab/selenium').absolute())
os.environ['SE_AVOID_STATS']='true'
opt=webdriver.FirefoxOptions()
opt.add_argument('-headless')
opt.set_preference('network.proxy.type',1)
for protocol in ['http','ssl']:
    opt.set_preference('network.proxy.'+protocol,'127.0.0.1')
    opt.set_preference('network.proxy.'+protocol+'_port',1)
with tempfile.TemporaryDirectory() as d:
    package=Path(d)/'local.xpi'
    with zipfile.ZipFile(package,'w') as out:
        for f in Path('build/extension').iterdir():
            if f.name!='manifest.json':out.write(f,f.name)
            else:
                m=json.loads(f.read_text())
                m['browser_specific_settings']={'gecko':{'id':'nospoil-local@invalid.example','data_collection_permissions':{'required':['none']}}}
                out.writestr('manifest.json',json.dumps(m))
    with webdriver.Firefox(options=opt) as driver:
        print('Firefox',driver.capabilities['browserVersion'])
        token=driver.install_addon(str(package),temporary=True)
        print('temporary install',bool(token))
        driver.uninstall_addon(token)
        print('temporary removal succeeded')
