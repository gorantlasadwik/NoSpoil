"""Synthetic probes only. Run one backend per process from repository root."""
from pathlib import Path
import wave,sys,time,json,ctypes as c,os,subprocess,hashlib,re
import numpy as np,psutil,imageio_ffmpeg as ff,av
lab=Path('research/lab').absolute()
sys.path[:0]=[str(lab/'asr'),str(lab/'wheels')]
dll=os.add_dll_directory(str(lab/'wheels/pywhispercpp-1.4.1.data/platlib'))
def synth():
    folder=lab/'wheels/espeakng_loader'
    lib=c.CDLL(str(folder/'espeak-ng.dll'))
    sr=lib.espeak_Initialize(2,0,str(folder).encode(),0)
    assert sr>0
    buf=[]
    @c.CFUNCTYPE(c.c_int,c.c_void_p,c.c_int,c.c_void_p)
    def collect(ptr,n,_):
        if ptr:buf.append(c.string_at(ptr,n*2))
        return 0
    lib.espeak_SetSynthCallback(collect)
    def say(txt,voice):
        assert lib.espeak_SetVoiceByName(voice.encode())==0
        b=txt.encode();buf.clear()
        assert lib.espeak_Synth(b,len(b)+1,0,1,0,1,None,None)==0
        lib.espeak_Synchronize()
        a=np.frombuffer(b''.join(buf),dtype='<i2')
        return a[np.flatnonzero(abs(a)>150)[0]:]
    for name,setup,answer in [('te','సాక్షి ఎవరు','నా అక్క'),('mixed','ఆ anonymous caller ఎవరో తెలుసా','మన principal')]:
        a=np.zeros(sr*20,dtype='<i2')
        for t,line in [(8,setup),(15.1,answer)]:
            phrase=say(line,'te');offset=round(t*sr)
            a[offset:offset+len(phrase)]=phrase
        with wave.open(str(lab/(name+'.wav')),'wb') as f:
            f.setparams((1,2,sr,0,'NONE',''));f.writeframes(a.tobytes())
def norm(s):return ''.join(x.lower() for x in s if x.isalnum() or x.isspace() or '\u0c00'<=x<='\u0c7f').split()
def err(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        z=[i]
        for j,y in enumerate(b):z.append(min(z[-1]+1,row[j+1]+1,row[j]+(x!=y)))
        row=z
    return row[-1]/len(a) if a else None
def verify(name,d):
    p=lab/name
    if hashlib.sha256(p.read_bytes()).hexdigest()!=d:raise ValueError(name)
    return p
if __name__=='__main__':
    backend=sys.argv[1]
    if backend=='synth':synth();sys.exit()
    refs={'new':('Who was the witness It was my sister','my sister'),'known':('My sister was the witness It was my sister','my sister'),'te':('సాక్షి ఎవరు నా అక్క','నా అక్క'),'mixed':('ఆ anonymous caller ఎవరో తెలుసా మన principal','మన principal'),'silence':('','')}
    adverse='--adverse' in sys.argv
    if adverse:
        refs={'quiet':refs['new'],'noise':refs['new'],'rapid':('Who was the witness It was my sister '*4,'')}
    out={};process=psutil.Process()
    for name,(ref,trigger) in refs.items():
        lang='te' if name in ('te','mixed') else 'en'
        path=lab/(name+'.wav')
        if name=='silence':
            with wave.open(str(path),'wb') as f:f.setparams((1,2,16000,0,'NONE',''));f.writeframes(bytes(32000*20))
        pcm=subprocess.check_output([ff.get_ffmpeg_exe(),'-loglevel','error','-i',str(path),'-ar','16000','-f','s16le','-'])
        t=time.perf_counter()
        if backend=='tiny':
            import tinyasr as tr
            pack=verify('en-ru-uk.tzf.gz','5215d4e6c90b9c119f1267862d83833ba5b6ea9c28c5df4ebefe4265e26f2f53') if lang=='en' else verify('ta-te-kn-ml.tzf.gz','650a602c38c3472f0edc7aed79419fa059dc1b8887dc2e49e2333503add04853')
            m=tr.Model(pack,vad=verify('vad.gz','4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13'),offline=True)
        elif backend=='faster':
            from faster_whisper import WhisperModel
            verify('model.bin','dcb76c6586fc06cbdac6dd21f14cfd129cc4cdd9dce19bf4ffa62e59cbe6e6d1')
            m=WhisperModel(str(lab),device='cpu',compute_type='int8',cpu_threads=1,local_files_only=True)
        else:
            from pywhispercpp.model import Model
            m=Model(str(verify('ggml-tiny.bin','be07e048e1e599ad46341c8d2a135645097a538221678b7acdd1b1919c6e1b21')),n_threads=1,language=lang,token_timestamps=True,max_len=1,split_on_word=True,print_progress=False)
        start=time.perf_counter();stream=[]
        if backend=='tiny':
            result=m.transcribe(path,language=lang)
            words=[(w.text,w.start,w.end) for w in result.words]
        elif backend=='faster':
            segs,_=m.transcribe(np.frombuffer(pcm,dtype="<i2").astype("f")/32768,language=lang,word_timestamps=True,beam_size=1)
            words=[(w.word,w.start,w.end) for s in segs for w in s.words]
        else:
            words=[(s.text,s.t0/100,s.t1/100) for s in m.transcribe(np.frombuffer(pcm,dtype='<i2').astype('f')/32768)]
        end=time.perf_counter()
        if backend=='tiny':
            with m.stream(language=lang) as s:
                for pos in range(0,len(pcm)+1,3200):
                    events=s.push(pcm[pos:pos+3200]) if pos<len(pcm) else s.finish()
                    for ev in events:
                        if isinstance(ev,tr.Commit):stream.append([pos/32000,[(w.text,w.start,w.end) for w in ev.words]])
        a=norm(ref);b=norm(' '.join(w[0] for w in words))
        match=next((round((w[1]-15.1)*1000) for i,w in enumerate(words) if w[1]>=12 and trigger and norm(' '.join(k[0] for k in words[i:]))==norm(trigger)),None)
        out[name]=dict(sha256=hashlib.sha256(pcm).hexdigest(),words=words,commits=stream,wer=err(a,b),cer=err(''.join(a),''.join(b)),onset_error_ms=match,load_s=start-t,decode_s=end-start,rtf=(end-start)/20,peak_process_bytes=process.memory_info().peak_wset)
        Path('evidence/'+backend+('-adverse' if adverse else '')+'.json').write_text(json.dumps(out,indent=2))
        print(name,out[name]['wer'],match,flush=True)
        del m

