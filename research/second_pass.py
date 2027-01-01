"""Second-pass alignment with the exact English transcripts. No model downloads."""
import time,sys,os,json,hashlib,subprocess,psutil
from pathlib import Path
os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1')
start=time.perf_counter()
sys.path.insert(0,str(Path('research/lab/align3').absolute()))
import torch,stable_whisper
torch.set_num_threads(1)
from speech import lab,verify,ff,np,norm
verify('model.bin','dcb76c6586fc06cbdac6dd21f14cfd129cc4cdd9dce19bf4ffa62e59cbe6e6d1')
m=stable_whisper.load_faster_whisper(str(lab),device='cpu',compute_type='int8',cpu_threads=1,local_files_only=True)
out=dict(load_s=time.perf_counter()-start,torch=torch.__version__,cases={})
for name in ['new','known','quiet','noise','te','mixed','silence']:
    raw=json.loads(Path('evidence/faster'+('-adverse' if name in ['noise','quiet'] else '')+'.json').read_text())[name]
    if raw['wer']!=0 or name in ('te','mixed','silence'):
        out['cases'][name]=dict(reason='abstain_text_or_language')
        continue
    pcm=subprocess.check_output([ff.get_ffmpeg_exe(),'-loglevel','error','-i',str(lab/(name+'.wav')),'-ar','16000','-f','s16le','-'])
    assert hashlib.sha256(pcm).hexdigest()==raw['sha256']
    text=('My sister was the witness.' if name=='known' else 'Who was the witness?')+' It was my sister.'
    assert norm(text)==norm(' '.join(w[0] for w in raw['words']))
    start=time.perf_counter()
    res=m.align(np.frombuffer(pcm,dtype='<i2').astype('f')/32768,text,language='en',verbose=None,regroup=False,vad=False)
    words=[(w.word,w.start,w.end) for w in res.all_words()] if res else []
    elapsed=time.perf_counter()-start
    match=next((round((w[1]-15.1)*1000) for i,w in enumerate(words) if norm(' '.join(k[0] for k in words[i:]))==['my','sister']),None)
    out['cases'][name]=dict(sha256=raw['sha256'],words=words,original_error_ms=raw['onset_error_ms'],aligned_error_ms=match,elapsed_s=elapsed,rtf=elapsed/20,peak_bytes=psutil.Process().memory_info().peak_wset)
    print(name,raw['onset_error_ms'],match,flush=True)
Path('evidence/second-pass.json').write_text(json.dumps(out,indent=2))
