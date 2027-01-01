"""Native Telugu plus synthetic English stress splices. Never distribute lab audio."""
import csv,wave,subprocess,sys,json,time,hashlib
import numpy as np,imageio_ffmpeg as ff
from slr66 import clips,lab,root,pack,errors,summary,Path,norm
import tinyasr
def audio(f):
    pcm=subprocess.check_output([ff.get_ffmpeg_exe(),'-loglevel','error','-i',str(f),'-ar','16000','-f','s16le','-'])
    x=np.frombuffer(pcm,dtype='<i2')
    keep=np.flatnonzero(np.abs(x.astype(float))>250)
    return x[keep[0]:keep[-1]+1]
def cases():
    english=list(csv.DictReader(Path('research/review30.tsv').open(encoding='utf8'),delimiter='\t'))
    native=list(clips())
    out=lab/'switch'
    out.mkdir(exist_ok=True)
    for i in range(24):
        f,ref=native[i//2 if i%2==0 else -1-i//2]
        path=out/f'{i}.wav'
        e=lab/'review30'/f'{i}-prior.wav'
        first,second=audio(f),audio(e)
        a,b=ref,english[i]['prior']
        if i%4>=2:first,second,a,b=second,first,b,a
        gap=[800,120,120,800][i%4]
        pad=lambda ms:np.zeros(ms*16,dtype='<i2')
        pcm=np.concatenate((pad(350),first,pad(gap),second,pad(350)))
        with wave.open(str(path),'wb') as w:
            w.setparams((1,2,16000,0,'NONE',''));w.writeframes(pcm.tobytes())
        yield path,a+' '+b,gap,len(pcm)/16000
def both(text):
    return any('\u0c00'<=c<='\u0c7f' for c in text) and any('a'<=c<='z' for c in text.lower())
if __name__=='__main__':
    dataset=list(cases())
    for lang in ['te','en']:
        m=tinyasr.Model(pack(lab,lang),vad=pack(lab,'vad'),offline=True,threads=1)
        rows=[]
        for path,ref,gap,duration in dataset:
            start=time.perf_counter()
            text=m.transcribe(path,language=lang).text
            elapsed=time.perf_counter()-start
            rows.append(dict(id=path.stem,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),gap_ms=gap,seconds=duration,
                elapsed=elapsed,both_scripts=both(text),**errors(ref,text)))
        result=summary(rows)
        result['both_scripts']=sum(r['both_scripts'] for r in rows)
        print(lang,result,flush=True)
        Path(f'evidence/switch-{lang}.json').write_text(json.dumps(dict(summary=result,rows=rows),indent=2))
