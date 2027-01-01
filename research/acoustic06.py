"""T08 isolated audio probes. Original procedural test music, no saved audio or transcript."""
from slr66 import *
from multilingual import decode
import numpy as np,tinyasr,io,contextlib,types,tempfile
from draft import transcribe
from urllib.request import urlopen
f=lab/'whispering.ogg'
if not f.exists():
    with urlopen('https://upload.wikimedia.org/wikipedia/commons/e/e8/Whispering-example.ogg',timeout=30) as r:f.write_bytes(r.read(30284))
assert hashlib.sha256(f.read_bytes()).hexdigest()=='bbdbe95dfe4742e27845c03fba3a8caf9f0f5ad65e34e512fd5609d155e6304e'
def music():
    # Original chord and percussion stress signal, independent of the recognizer.
    sr=16000
    t=np.arange(sr*20)/sr
    audio=np.zeros_like(t)
    rng=np.random.default_rng(166)
    for i,notes in enumerate([(45,52,60,66),(41,48,57,62),(50,57,65,69),(43,50,59,64),(46,53,60,65),(48,55,62,69),(42,49,57,64),(45,52,59,62)]):
        for j,n in enumerate(notes):
            tau=t-i*2.5-j*.06
            freq=440*2**((n-69)/12)
            env=np.clip(tau*25,0,1)*np.exp(-np.maximum(0,tau)*1.15)
            audio+=env*(np.sin(tau*freq*2*np.pi)+.15*np.sin(tau*freq*4*np.pi))
    beat=t%.625
    audio+=1.5*np.sin(2*np.pi*(68*beat+6*(1-np.exp(-28*beat))))*np.exp(-16*beat)
    audio+=.25*rng.normal(size=t.size)*np.exp(-40*((t+.3125)%.625))
    return (audio*2450).astype('<i2')
voice=decode(f)
bed=music()
clean=decode(lab/'new.wav')
mixed=np.clip(bed.astype('int32')+clean,-32768,32767).astype('<i2')
whisper=np.pad(voice,(8000,8000))
if __name__=='__main__':
    rows=[]
    with tempfile.TemporaryDirectory() as td:
        for kind,samples in [('silence',np.zeros(80000,dtype='<i2')),('instrumental',bed),('whisper',whisper),('rapid',decode(lab/'rapid.wav')),('speech_music',mixed)]:
            src=Path(td)/(kind+'.wav');out=src.with_suffix('.draft.srt')
            with wave.open(str(src),'wb') as w:
                w.setparams((1,2,16000,0,'NONE',''));w.writeframes(samples.tobytes())
            before=src.read_bytes()
            start=time.perf_counter()
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    transcribe(types.SimpleNamespace(lang='en',packs=lab,media=src,output=out))
                meta=json.loads(out.with_suffix('.words.json').read_bytes())
                assert meta['draft'] and not meta['corrections'] and meta['original_digest']==hashlib.sha256(out.read_bytes()).hexdigest()
                text=' '.join(w['token'] for w in meta['words'])
                status='draft_only'
            except ValueError as e:
                assert str(e) in ['timing_conflict','weak_alignment'] and not out.exists()
                text='';status=str(e)
            assert before==src.read_bytes() and not src.with_suffix('.srt').exists() and not list(Path(td).glob('*.part'))
            ref='whispering' if kind=='whisper' else ('Who was the witness It was my sister '*(4 if kind=='rapid' else 1)) if kind in ('speech_music','rapid') else ''
            row=dict(kind=kind,status=status,spoken_words=len(norm(text)),duration_s=len(samples)/16000,elapsed_s=time.perf_counter()-start,**errors(ref,text))
            rows.append(row);print(kind,status,row['word_errors'],flush=True)
    Path('evidence/acoustic-06.json').write_text(json.dumps(rows,indent=1))
