"""G0-only synthetic pair and stress probes. Run voices.ps1 first."""
from pathlib import Path
import json, subprocess, wave, hashlib, os, bisect, shutil
import numpy as np, imageio_ffmpeg as ff
root=Path(__file__).resolve().parent
os.chdir(root/'lab')
def speech(i):
    with wave.open(f'{i}.wav','rb') as f:
        assert f.getnchannels()==1 and f.getsampwidth()==2
        a=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')
        on=np.flatnonzero(abs(a)>150)
        return f.getframerate(),a[on[0]:on[-1]+1]
exe=ff.get_ffmpeg_exe()
results={}
for scene,prior in [('new',0),('known',1),('demo',8)]:
    demo=scene=='demo'
    rate,_=speech(0)
    track=np.zeros(rate*(120 if demo else 20),dtype='<i2')
    events=[(8,prior),(12,4 if demo else 2),(15.1,3)]
    if demo: events.extend([(32,5),(34,6),(63,7)])
    for t,i in events:
        sr,w=speech(i)
        assert sr==rate
        off=round(t*sr)
        track[off:off+len(w)]=w
    with wave.open(scene+'.wav','wb') as f:
        f.setparams((1,2,rate,0,'NONE','')); f.writeframes(track.tobytes())
    subprocess.run([exe,'-loglevel','error','-y','-f','lavfi','-i','color=c=0x122739:size=640x360:rate=25','-i',scene+'.wav','-shortest','-c:v','libx264','-preset','ultrafast','-c:a','aac',scene+'.mp4'],check=True)
    q=['Who was the witness?','My sister was the witness.','Who saw the robbery?'][2 if demo else prior]
    a='The only witness was' if demo else 'It was'
    s=f'1\n00:00:08,000 --> 00:00:11,000\n{q}\n\n2\n00:00:12,000 --> 00:00:17,200\n{a} my sister.\n'
    if demo:s+='\n3\n00:00:32,000 --> 00:00:36,500\nI stopped to get a coffee.\n\n4\n00:01:03,000 --> 00:01:07,000\n[OFFSCREEN] The train is leaving.\n'
    Path(scene+'.srt').write_text(s,encoding='utf8')
    results[scene]={'pcm_sha256':hashlib.sha256(track).hexdigest()}
    if demo:continue
    for method,split in [('original',False),('line',True),('pause',15.1-12-len(speech(2)[1])/rate>0.6),('manual_fixture',prior==0),('context','sister' not in q and q.endswith('?')),('word_sync_oracle',True)]:
        visible=15100 if split else 12000
        results[scene][method]=dict(first_phrase_ms=visible,early_reveal_ms=max(0,15100-visible) if prior==0 else None,delay_ms=max(0,visible-15100),changed_known=bool(prior==1 and split),wording_kept=True,fragment_min_ms=2100 if split and method!='word_sync_oracle' else (None if split else 5200))
    # Neutral full-cue reference for independent whole-track comparison.
    if Path('env/Scripts/ffs.exe').exists():
        proc=subprocess.run(['env/Scripts/ffs.exe',scene+'.srt','-i',scene+'.srt','-o',scene+'.synced.srt'],capture_output=True,timeout=90)
        Path(scene+'.log').write_bytes(proc.stderr)
        results[scene]['ffsubsync']={'rc':proc.returncode,'cue2':Path(scene+'.synced.srt').read_text().splitlines()[5] if not proc.returncode else None}
starts=list(range(0,7200000,2000))
assert all(starts[bisect.bisect_right(starts,i)-1]<=i for i in range(0,7200000,10))
results['stress']={'simulated_ms':7200000,'samples':720000,'late_tail_ms':17200-16800,'late_valid':17200-16800>=1000,'unknown_context_action':'abstain' if not ''.endswith('?') else 'split'}
# Inject a crash between disable and restore, no finally callback.
for hide in (True,False):
    visible=True
    try:
        if hide:visible=False
        raise ConnectionError()
    except ConnectionError:pass
    results['native_visible_on_disconnect_hide_'+str(hide)]=visible
(root/'probe.json').write_text(json.dumps(results,indent=2))
print(results)
