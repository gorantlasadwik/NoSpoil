"""Test actual HKCU registrations on fresh hosted Windows test runners only."""
import os,sys,winreg,json,zipfile,subprocess,struct
from pathlib import Path
from tempfile import TemporaryDirectory

if not (os.getenv('GITHUB_ACTIONS')=='true' and os.getenv('RUNNER_ENVIRONMENT')=='github-hosted'):
    raise SystemExit('Use a disposable GitHub-hosted Windows runner')
previous, current = Path(sys.argv[1]), Path(sys.argv[2])
eid='abcdefghijklmnop'*2
origin='chrome-extension://'+eid+'/'
for browser, vendor in [('chrome',r'Google\Chrome'),('edge',r'Microsoft\Edge')]:
    key=r'Software'+ '\\'+vendor+r'\NativeMessagingHosts\org.nospoil.captions'
    def registered():
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,key) as opened:
                return winreg.QueryValue(opened,None)
        except FileNotFoundError:return None
    assert not registered()
    with TemporaryDirectory() as tmp:
        project=Path(tmp)/'keep.nospoil.json'
        original=Path('fixtures/golden.json').read_bytes()
        project.write_bytes(original)
        for archive in (previous,current,previous):
            with TemporaryDirectory(dir=tmp) as d:
                folder=Path(d)
                with zipfile.ZipFile(archive) as z:
                    assert all(Path(n).name==n for n in z.namelist())
                    z.extractall(folder)
                def change(action):
                    subprocess.run([sys.executable,str(folder/'register_helper.py'),action,browser,eid],
                                   check=True,timeout=10,capture_output=True)
                change('install')
                try:
                    change('install')
                    manifest=Path(registered())
                    assert manifest.parent.samefile(folder)
                    settings=json.loads(manifest.read_bytes())
                    assert settings['allowed_origins']==[origin] and settings['type']=='stdio'
                    cmd=Path(settings['path'])
                    assert cmd.is_file() and cmd.parent.samefile(folder)
                    # A malformed request without consent must return locally and terminate.
                    msg=struct.pack('<I',2)+b'{}'
                    result=subprocess.run([str(cmd)],input=msg,capture_output=True,timeout=10,check=True)
                    n,=struct.unpack('<I',result.stdout[:4])
                    assert n==len(result.stdout)-4
                    assert json.loads(result.stdout[4:])=={'error':'confirmation_needed'}
                finally:
                    change('remove')
                assert registered() is None and not manifest.exists() and not cmd.exists()
                assert project.read_bytes()==original
                print('PASS',browser,archive.name,'registration, framed refusal, worker exit and removal')
