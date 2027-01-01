"""User-level optional Chrome/Edge native host registration. Never starts a listener."""
from pathlib import Path
import argparse,json,re,sys,os
NAME='org.nospoil.captions'
ROOTS={'chrome':r'Software\Google\Chrome\NativeMessagingHosts',
       'edge':r'Software\Microsoft\Edge\NativeMessagingHosts'}
def config(folder,browser,eid):
    if not re.fullmatch('[a-p]{32}',eid):raise ValueError('check_extension_id')
    if browser not in ROOTS:raise ValueError('check_browser')
    path=folder/('start-'+browser+'.cmd')
    if any(c in str(path)+sys.executable for c in '%!\r\n"'):raise ValueError('use_plain_folder')
    return dict(name=NAME,description='NoSpoil subtitle lookup',path=str(path),type='stdio',
                allowed_origins=['chrome-extension://'+eid+'/'])
def setup(browser,eid,operation):
    import winreg
    folder=Path(__file__).resolve().parent
    host=folder/'subtitle_sources.py'
    if not host.is_file():raise ValueError('host_missing')
    settings=config(folder,browser,eid)
    launch=Path(settings['path'])
    manifest=launch.with_suffix('.json')
    key=ROOTS[browser]+'\\'+NAME
    contents={launch:('@echo off\r\n"'+sys.executable+'" -I "%~dp0subtitle_sources.py" "chrome-extension://'+eid+'/"\r\n').encode('mbcs'),
              manifest:json.dumps(settings,indent=2).encode()}
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,key) as opened:
            old=winreg.QueryValue(opened,None)
    except FileNotFoundError:old=None
    if old is not None and old!=str(manifest):raise ValueError('another_registration')
    for f,data in contents.items():
        if f.is_symlink() or (f.exists() and f.read_bytes()!=data):raise ValueError('changed_registration')
    if operation=='install':
        for f,data in contents.items():
            if not f.exists():
                with f.open('xb') as out:out.write(data)
        winreg.SetValue(winreg.HKEY_CURRENT_USER,key,winreg.REG_SZ,str(manifest))
    else:
        if old:winreg.DeleteKey(winreg.HKEY_CURRENT_USER,key)
        for f in contents:f.unlink(missing_ok=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description='Register the optional helper for one unpacked NoSpoil Companion ID')
    p.add_argument('action',choices=['plan','install','remove'])
    p.add_argument('browser',choices=ROOTS)
    p.add_argument('id')
    a=p.parse_args()
    config(Path(__file__).resolve().parent,a.browser,a.id)
    if a.action!='plan':setup(a.browser,a.id,a.action)
    print(a.action,a.browser,NAME,'for a single extension ID, current Windows user')
