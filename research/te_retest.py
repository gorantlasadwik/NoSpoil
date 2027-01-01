"""Try local segmentation and gain on failed Telugu and mixed recognition controls."""
from speech import lab,ff,verify,np,subprocess,err,norm,Path,hashlib,time,json
from onsets import starts
import tinyasr as tr
model=tr.Model(verify('ta-te-kn-ml.tzf.gz','650a602c38c3472f0edc7aed79419fa059dc1b8887dc2e49e2333503add04853'),
    vad=verify('vad.gz','4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13'),offline=True,threads=1)
reports=[]
for case,text in [('te','సాక్షి ఎవరు నా అక్క'),('mixed','ఆ anonymous caller ఎవరో తెలుసా మన principal'),('silence','')]:
    raw=subprocess.check_output([ff.get_ffmpeg_exe(),'-loglevel','error','-i',str(lab/(case+'.wav')),'-ar','16000','-f','s16le','-'])
    detected=starts(raw)
    for gain in [False,True]:
        pcm=np.frombuffer(raw,dtype='<i2').astype(float)
        if gain:pcm*=26000/max(1,np.abs(pcm).max())
        for segmented in [False,True]:
            windows=[(0,len(pcm))]
            if segmented and detected:
                windows=[(max(0,(x-300)*16),min(len(pcm),(detected[i+1]-300)*16 if i+1<len(detected) else len(pcm))) for i,x in enumerate(detected)]
            heard=[]
            t=time.monotonic()
            for a,b in windows:
                chunk=pcm[a:b].astype('<i2').tobytes()
                with model.stream(language='te') as s:
                    for i in range(0,len(chunk)+3200,3200):
                        events=s.push(chunk[i:i+3200]) if i<len(chunk) else s.finish()
                        for ev in events:
                            if isinstance(ev,tr.Commit):heard.extend((w.text,round(w.start*1000+a/16)) for w in ev.words)
            words=norm(' '.join(w for w,_ in heard))
            ref=norm(text)
            row=dict(case=case,hash=hashlib.sha256(raw).hexdigest(),gain=gain,segmented=segmented,regions=detected,
                words=heard,wer=err(ref,words),cer=err(''.join(ref),''.join(words)),exact=words==ref,
                elapsed_s=round(time.monotonic()-t,3),automatic=False)
            reports.append(row)
            print(case,gain,segmented,len(heard),row['wer'],flush=True)
Path('evidence/te-retry.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2),encoding='utf8')
assert not any(row['words'] for row in reports if row['case']=='silence')
