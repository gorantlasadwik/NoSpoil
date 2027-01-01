"""Evaluate only re-recognised speech spans. Never authorise display or supply missing text."""
from speech import verify,lab,np,ff,hashlib,subprocess,norm,time,Path,json
from onsets import starts
from faster_whisper import WhisperModel
verify('model.bin','dcb76c6586fc06cbdac6dd21f14cfd129cc4cdd9dce19bf4ffa62e59cbe6e6d1')
m=WhisperModel(str(lab),device='cpu',compute_type='int8',cpu_threads=1,local_files_only=True)
cases=json.loads(Path('evidence/onsets.json').read_bytes())
results={}
for name,r in cases.items():
    pcm=subprocess.check_output([ff.get_ffmpeg_exe(),'-loglevel','error','-i',str(lab/(name+'.wav')),'-ar','16000','-f','s16le','-'])
    assert hashlib.sha256(pcm).hexdigest()==r['sha256']
    lang='te' if name in ('te','mixed') else 'en'
    expected={'te':'నా అక్క','mixed':'మన principal'}.get(name,'my sister')
    trials=[]
    for i,onset in enumerate(starts(pcm)):
        end=min(onset+2200,(r['detected_ms']+[len(pcm)//32])[i+1]-100)
        begin=max(0,onset-180)
        chunk=np.frombuffer(pcm[begin*32:end*32],dtype='<i2').astype('f')/32768
        t=time.perf_counter()
        segs,_=m.transcribe(chunk,language=lang,beam_size=1,word_timestamps=True)
        words=[(w.word,begin+round(w.start*1000),begin+round(w.end*1000)) for s in segs for w in s.words]
        matched=norm(' '.join(w[0] for w in words))==norm(expected)
        trials.append(dict(onset=onset,words=words,match=matched,elapsed=time.perf_counter()-t))
    matches=[t for t in trials if t['match']]
    candidate=None
    if len(matches)==1 and r['tiny_ms'] is not None and abs(matches[0]['onset']-r['tiny_ms'])<=200:
        candidate=matches[0]['onset']
    results[name]=dict(segments=trials,review_ms=candidate,preexisting_reference_ms=15100 if name!='silence' else None,automatic=False)
    print(name,'matches',len(matches),'review',candidate,flush=True)
Path('evidence/recheck.json').write_text(json.dumps(results,indent=2))
