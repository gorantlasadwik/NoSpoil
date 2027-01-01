"""Synthetic stress transfer. Three voices, three unseen phrases, changed onsets and negative controls."""
from speech import verify,lab,np,ff,hashlib,subprocess,norm,time,Path,json,wave
from onsets import starts
import tinyasr as tr
from faster_whisper import WhisperModel
verify('model.bin','dcb76c6586fc06cbdac6dd21f14cfd129cc4cdd9dce19bf4ffa62e59cbe6e6d1')
fw=WhisperModel(str(lab),device='cpu',compute_type='int8',cpu_threads=1,local_files_only=True)
tiny=tr.Model(verify('en-ru-uk.tzf.gz','5215d4e6c90b9c119f1267862d83833ba5b6ea9c28c5df4ebefe4265e26f2f53'),vad=verify('vad.gz','4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13'),offline=True,threads=1)
def load(voice,part):
    data=subprocess.check_output([ff.get_ffmpeg_exe(),'-loglevel','error','-i',str(lab/f'transfer-{voice}-{part}.wav'),'-ar','16000','-f','s16le','-'])
    signal=np.frombuffer(data,dtype='<i2')
    inds=np.flatnonzero(abs(signal)>150)
    return signal[inds[0]:inds[-1]+1]
def probe(signal,target):
    pcm=signal.astype('<i2').tobytes()
    path=lab/'transfer-probe.wav'
    with wave.open(str(path),'wb') as f:
        f.setparams((1,2,16000,0,'NONE',''));f.writeframes(pcm)
    w=tiny.transcribe(path,language='en').words
    tokens=norm(' '.join(x.text for x in w))
    marked=[round(w[i].start*1000) for i in range(len(w)) if norm(' '.join(x.text for x in w[i:i+len(target)]))==target]
    onsets=starts(pcm)
    matches=[]
    for i,onset in enumerate(onsets):
        cut=signal[16*max(0,onset-180):16*min(onset+2200,(onsets+[len(signal)//16])[i+1]-100)]
        if len(cut)<1600:continue
        segs,_=fw.transcribe(cut.astype('f')/32768,language='en',beam_size=1,word_timestamps=True)
        if norm(' '.join(x.text for x in segs))==target:matches.append(onset)
    at=matches[0] if len(marked)==len(matches)==1 and abs(matches[0]-marked[0])<=200 else None
    return dict(digest=hashlib.sha256(pcm).hexdigest(),acoustic=onsets,tiny_matches=marked,fw_matches=matches,review_ms=at,automatic=False)
results=[]
for i,voice in enumerate(['Hazel','Zira','David']):
    for j,target in enumerate(['the school bus','our music teacher','the missing key']):
        setup,phrase=load(i,2*j),load(i,2*j+1)
        offset=3157+421*j+127*i
        for mode in ['clean','noise','repeat','absent']:
            a=np.zeros(9*16000)
            a[16000:16000+len(setup)]=setup
            if mode!='absent':a[offset*16:offset*16+len(phrase)]=phrase
            if mode=='repeat':a[96000:96000+len(phrase)]=phrase
            if mode=='noise':a+=np.random.default_rng(901+i*3+j).normal(0,900,len(a))
            r=probe(np.clip(a,-32768,32767),norm(target))
            r.update(voice=voice,target=target,mode=mode,reference_ms=offset if mode in ['clean','noise'] else None)
            results.append(r)
            Path('evidence/transfer.json').write_text(json.dumps(results,indent=2))
            print(voice,mode,j,r['review_ms'],r['reference_ms'],flush=True)
assert not any(r['review_ms'] is not None and r['reference_ms'] is None for r in results)
