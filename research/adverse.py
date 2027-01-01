"""Synthetic stress variants. Low-level speech is not an actual whisper."""
from pathlib import Path
import wave,numpy as np
lab=Path('research/lab')
with wave.open(str(lab/'new.wav'),'rb') as f:
    params=f.getparams();sr=f.getframerate()
    signal=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2').astype(float)
def write(name,pcm):
    with wave.open(str(lab/(name+'.wav')),'wb') as f:
        f.setparams(params);f.writeframes(np.clip(pcm,-32768,32767).astype('<i2').tobytes())
write('quiet',signal*.025)
write('noise',signal+np.random.default_rng(45).normal(0,900,len(signal)))
rapid=np.zeros_like(signal)
clips=[signal[int(sr*t):int(sr*(t+d))] for t,d in [(8,1.1),(12,.65),(15.1,.8)]]
turns=np.concatenate(clips*4)
rapid[sr:sr+len(turns)]=turns
write('rapid',rapid)
