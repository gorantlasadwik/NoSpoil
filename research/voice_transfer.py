"""Try tempo-only and resampling transforms on synthetic failure controls. No product adaptation."""
from slr66 import *
import tinyasr,imageio_ffmpeg as ff,subprocess
model=tinyasr.Model(pack(lab,'te'),vad=pack(lab,'vad'),offline=True,threads=1)
rows=[]
for tag,ref in [('te','సాక్షి ఎవరు నా అక్క'),('mixed','ఆ anonymous caller ఎవరో తెలుసా మన principal'),('silence','')]:
    raw=lab/(tag+'.wav')
    for method in ['atempo','asetrate']:
        for rate in [.75,.9,1.1,1.25]:
            filt='aresample=16000,'+(f'atempo={rate}' if method=='atempo' else f'asetrate={round(16000*rate)},aresample=16000')
            pcm=subprocess.check_output([ff.get_ffmpeg_exe(),'-loglevel','error','-i',raw,'-ac','1','-af',filt,'-f','f32le','-'])
            chunks=(pcm[i:i+64000] for i in range(0,len(pcm),64000))
            w=[t[0] for code,items in model._native.transcribe(chunks,*model._languages('te')) for t in items]
            rows.append(dict(tag=tag,filter=filt,tokens=len(w),**errors(ref,' '.join(w))))
    print(tag,[(r['tokens'],r['word_errors']) for r in rows[-8:]],flush=True)
Path('evidence/voice-transfer.json').write_text(json.dumps(rows,indent=2))
assert all(r['empty'] for r in rows if r['tag']=='silence')
