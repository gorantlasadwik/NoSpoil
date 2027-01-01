"""Pilot acoustic cross-check. Never schedules an edit or changes the transcript."""
from pathlib import Path
import numpy as np
import json,subprocess,hashlib,statistics
import imageio_ffmpeg as ff

def starts(pcm):
    # 20 ms windows. Ignore the DC component and isolated clicks.
    a=np.frombuffer(pcm,dtype='<i2').astype(float)
    a=a[:len(a)//320*320].reshape(-1,320)
    rms=a.std(axis=1)
    if len(rms)<25:return []
    floor,peak=np.percentile(rms,[30,98])
    if peak<max(5,floor*1.45):return []
    threshold=max(4,floor*1.18,floor+.06*(peak-floor))
    active=rms>threshold
    return [20*i for i in range(10,len(active)-5)
            if active[i] and not active[i-10:i].any() and active[i:i+5].sum()>=3]

def check(pcm,first,second):
    if first is None or second is None:return dict(reason='unmatched',suggestion_ms=None)
    near=[x for x in starts(pcm) if abs(x-first)<=200]
    if len(near)!=1:return dict(reason='ambiguous_audio',suggestion_ms=None)
    if abs(first-second)>250:return dict(reason='backends_disagree',suggestion_ms=None)
    if abs(near[0]-second)>200:return dict(reason='onset_disagreement',suggestion_ms=None)
    return dict(reason='review_only',suggestion_ms=statistics.median([first,second,near[0]]))

def suffix(words):
    # Last exact occurrence, require a preceding copula in the same language.
    keys=[w[0].strip(' .?!').lower() for w in words]
    return round(words[-2][1]*1000) if keys[-3:]==['was','my','sister'] else None

if __name__=='__main__':
    results={}
    for name in ['new','known','quiet','noise','silence','te','mixed']:
        path=Path('research/lab')/(name+'.wav')
        pcm=subprocess.check_output([ff.get_ffmpeg_exe(),'-loglevel','error','-i',str(path),'-ar','16000','-f','s16le','-'])
        tag='-adverse' if name in ['quiet','noise'] else ''
        times=[]
        for backend in ['tiny','faster']:
            row=json.loads(Path('evidence/'+backend+tag+'.json').read_bytes())[name]
            assert hashlib.sha256(pcm).hexdigest()==row['sha256']
            times.append(suffix(row['words']) if row['wer']==0 else None)
        r=check(pcm,*times)
        results[name]=dict(sha256=hashlib.sha256(pcm).hexdigest(),detected_ms=starts(pcm),tiny_ms=times[0],faster_ms=times[1],**r)
        print(name,times,starts(pcm),r)
    assert results['noise']['suggestion_ms'] is None
    assert all(results[k]['suggestion_ms'] is None for k in ['silence','te','mixed'])
    assert all(results[k]['suggestion_ms'] is not None for k in ['new','known'])
    Path('evidence/onsets.json').write_text(json.dumps(results,indent=2))
