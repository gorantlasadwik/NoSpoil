"""Generate test audio on the runner. Only aggregate JSON goes into artifacts."""
import sys, hashlib, subprocess, wave, shutil, time, urllib.request
from pathlib import Path
import numpy as np
sys.path.insert(0,'tools')
import pack_manager as packs
lab=Path('research/lab')
lab.mkdir(exist_ok=True,parents=True)
for i in range(3):
    try:
        packs.fetch(lab/'weights','en')
        break
    except ValueError:
        if i==2:raise
        time.sleep(5)
for k in ['en','vad']:
    shutil.copy(packs.pack(packs.destination(lab/'weights','en'),k),lab)
url='https://upload.wikimedia.org/wikipedia/commons/e/e8/Whispering-example.ogg'
req=urllib.request.Request(url,headers={'User-Agent':'NoSpoil/0.7 (+https://github.com/gorantlasadwik/NoSpoil)'})
with urllib.request.urlopen(req, timeout=30) as r:data=r.read(30285)
assert hashlib.sha256(data).hexdigest()=='bbdbe95dfe4742e27845c03fba3a8caf9f0f5ad65e34e512fd5609d155e6304e'
(lab/'whispering.ogg').write_bytes(data)
for i,text in enumerate(('Who was the witness?', 'It was', 'my sister.')):
    subprocess.run(['espeak-ng','-v','en-us','-s','198','-w',str(lab/f'{i}.wav'),text],check=True)
with wave.open(str(lab/'0.wav')) as w:sr=w.getframerate()
audio=np.zeros(20*sr,dtype='<i2')
for i,offset in enumerate((8,12,15.1)):
    with wave.open(str(lab/f'{i}.wav')) as w:
        assert w.getnchannels()==1 and w.getsampwidth()==2 and w.getframerate()==sr
        data=np.frombuffer(w.readframes(w.getnframes()),dtype='<i2')
    on=np.flatnonzero(abs(data)>150)
    clip=data[on[0]:on[-1]+1]
    start=round(offset*sr)
    audio[start:start+len(clip)]=clip
with wave.open(str(lab/'new.wav'),'wb') as w:
    w.setparams((1,2,sr,0,'NONE',''))
    w.writeframes(audio.tobytes())
import adverse
