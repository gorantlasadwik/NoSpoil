"""Test abrupt termination and restart in isolated mpv and LibVLC processes."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib,subprocess as sp,time,os,shutil,json
import imageio_ffmpeg as ff
lab=Path('research/lab')
sources=[lab/x for x in ['demo.mp4','demo.srt','demo.nospoil.en.srt']]
def digests():return [hashlib.sha256(f.read_bytes()).hexdigest() for f in sources]
before=digests()
with TemporaryDirectory() as d:
    tmp=Path(d);signal=tmp/'ready.txt';probe=tmp/'check.lua'
    probe.write_text("""
local function check()
    local sid=mp.get_property_number('sid',-1)
    local text=mp.get_property('sub-text','')
    local want=os.getenv('NS_ATTACH')
    local matches=text:find('witness') and (want=='yes' and not text:find('sister') or want=='no' and text:find('sister'))
    if sid<1 or not matches then mp.commandv('quit',13) return end
    local f=assert(io.open(os.getenv('NS_SIGNAL'),'w'))
    f:write(tostring(sid))
    f:close()
    if want=='no' then mp.commandv('quit',0) end
end
mp.register_event('file-loaded',function()
    mp.set_property_bool('pause',true)
    if os.getenv('NS_ATTACH')=='yes' then mp.commandv('script-message-to','nospoil','attach') end
    mp.add_timeout(.6,function()mp.commandv('seek','13','absolute+exact')end)
    mp.add_timeout(1.4,check)
end)
mp.add_timeout(10,function()mp.commandv('quit',14)end)
""")
    mpv=shutil.which('mpv.exe')
    assert mpv
    def start(attach):
        signal.unlink(missing_ok=True)
        p=sp.Popen([mpv,'--no-config','--load-scripts=no','--sub-auto=no','--audio=no','--vo=null','--no-terminal','--sub-file='+str(sources[1]),'--script='+str(probe)]+(['--script=adapters/mpv/nospoil.lua'] if attach else [])+[sources[0]],env={**os.environ,'NS_ATTACH':'yes' if attach else 'no','NS_SIGNAL':str(signal)})
        try:
            deadline=time.monotonic()+15
            while not signal.exists() and p.poll() is None and time.monotonic()<deadline:time.sleep(.05)
            assert signal.exists(),p.poll()
            if attach:p.terminate()
            code=p.wait(timeout=6)
            if not attach:assert code==0
            return int(signal.read_text())
        finally:
            if p.poll() is None:p.kill();p.wait()
    added=start(True);original=start(False)
    assert added!=original
    print(json.dumps(dict(host='mpv',killed_with_selected=added,restart_source_without_script=original,caption_checked=True)),flush=True)
    dual=tmp/'రెండు.mp4'
    sp.run([ff.get_ffmpeg_exe(),'-loglevel','error','-i',sources[0],'-map','0:v','-map','0:a','-map','0:a','-c','copy','-metadata:s:a:0','language=eng','-metadata:s:a:1','language=und',dual],check=True)
    folder=Path(shutil.which('vlc.exe')).parent
    env={**os.environ,'PATH':str(folder)+os.pathsep+os.environ['PATH'],'VLC_PLUGIN_PATH':str(folder/'plugins')}
    cmd=[Path('build/VlcProbe.exe'),dual,sources[1],sources[2]]
    proc=sp.Popen(cmd,env=env,stdout=sp.PIPE,stderr=sp.DEVNULL,text=True)
    try:
        lines=[proc.stdout.readline().strip() for _ in range(3)]
        assert lines[-1].startswith('add=0 selected='),lines
        proc.terminate();proc.wait(timeout=5)
        print(json.dumps(dict(host='LibVLC',terminated_after_attach=lines)),flush=True)
    finally:
        if proc.poll() is None:proc.kill();proc.wait()
    for trial in range(2):
        r=sp.run(cmd,env=env,stdout=sp.PIPE,stderr=sp.DEVNULL,text=True,timeout=30)
        print(json.dumps(dict(host='LibVLC',restart=trial+1,two_audio_streams=True,output=r.stdout.splitlines(),rc=r.returncode)),flush=True)
        assert r.returncode==0 and 'match_paused=True' in r.stdout and 'match_resumed=True' in r.stdout
    assert before==digests()
    print(json.dumps(dict(sha256=before,unchanged=True)))
