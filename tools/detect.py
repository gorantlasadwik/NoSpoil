"""Native detector with optional mono 16-bit PCM WAVE input. No transcript upload."""
from array import array
from pathlib import Path
import hashlib,json,sys,subprocess,wave,math,argparse

def levels(wav):
    if wav.stat().st_size>32*1024*1024:raise ValueError('audio_limit')
    result=[]
    with wave.open(str(wav),'rb') as f:
        rate=f.getframerate()
        if not (8000<=rate<=48000 and rate%50==0 and f.getnchannels()==1 and f.getsampwidth()==2):
            raise ValueError('use_mono_pcm16')
        if not 0<f.getnframes()<=180*rate:raise ValueError('audio_limit')
        n=rate//50
        for _ in range(f.getnframes()//n):
            samples=array('h',f.readframes(n))
            if sys.byteorder!='little':samples.byteswap()
            if len(samples)!=n:raise ValueError('truncated')
            square=sum(x*x for x in samples)/n
            result.append(int(math.sqrt(max(0,square-(sum(samples)/n)**2))+.5))
    return result

def speech_model(packs):
    from importlib.metadata import version
    if version('tinyasr')!='0.3.0':raise ValueError('runtime_revision')
    from tinyasr import Model
    from draft import pack
    return Model(pack(packs,'en'),vad=pack(packs,'vad'),offline=True,threads=1)

def segment_words(media,model,intervals):
    """Retry within exact subtitle windows. No words cross the selected cut."""
    import av,tinyasr
    converter=av.AudioResampler(format='s16',layout='mono',rate=16000)
    pcm=bytearray()
    with media.open('rb') as f,av.open(f,format='wav',options={'protocol_whitelist':'pipe'}) as c:
        for frame in c.decode(audio=0):
            for b in converter.resample(frame):
                pcm.extend(memoryview(b.planes[0])[:b.samples*2])
                if len(pcm)>180*32000:raise ValueError('audio_limit')
        for b in converter.resample(None):pcm.extend(memoryview(b.planes[0])[:b.samples*2])
    words=[]
    for cue in intervals:
        a,b=cue['start'],cue['end']
        if b>180000000 or a<0 or b<=a or b-a>30000000:continue
        piece=bytes(pcm[a*16//1000*2:b*16//1000*2])
        with model.stream(language='en') as stream:
            for offset in range(0,len(piece)+3200,3200):
                events=stream.push(piece[offset:offset+3200]) if offset<len(piece) else stream.finish()
                for e in events:
                    if isinstance(e,tinyasr.Commit):
                        words.extend(dict(token=w.text,start=a+round(w.start*1e6),end=a+round(w.end*1e6)) for w in e.words)
    return words

def detect(track,media=None,window=8,model=None,*,retry=False):
    here=Path(__file__).resolve().parent
    exe='nospoil.exe' if sys.platform=='win32' else 'nospoil'
    engine=here/exe
    if not engine.is_file():engine=here.parent/'target'/'release'/exe
    args=[engine,'detect',track,str(window)]
    if track.stat().st_size>8*1024**2:raise ValueError('track_limit')
    payload=None
    if media is not None:
        original=hashlib.sha256(media.read_bytes()).digest() if model is not None and media.stat().st_size<=32*1024*1024 else None
        rms=levels(media)
        features=dict(version=1,digest=hashlib.sha256(track.read_bytes()).hexdigest(),rms=rms)
        if model is not None:
            result=model.transcribe(media,language='en')
            if original!=hashlib.sha256(media.read_bytes()).digest():raise ValueError('stale_audio')
            features['transcript']=[dict(token=w.text,start=round(w.start*1e6),end=round(w.end*1e6)) for w in result.words]
        args.append('-')
        payload=json.dumps(features,separators=(',',':')).encode()
    elif model is not None:raise ValueError('missing_audio')
    process=subprocess.run(args,input=payload,capture_output=True,timeout=30)
    if process.returncode:raise ValueError(json.loads(process.stderr)['error'])
    rows=[json.loads(line) for line in process.stdout.splitlines()]
    if retry and model is not None:
        ids={r['cue'] for r in rows if r['timing']=='speech_count_mismatch'}
        if 0<len(ids)<=32:
            inspect=subprocess.run([engine,'inspect',track],capture_output=True,timeout=15,check=True)
            cues=[c for c in map(json.loads,inspect.stdout.splitlines()) if 'cue' in c]
            # Allow decoder warm-up in the preceding gap only. Never sample
            # another cue, relax the word match or move a reported onset.
            for lead in (0,150000):
                pieces=[]
                previous=0
                for cue in cues:
                    if cue['cue'] in ids:
                        start=max(previous,cue['start']-lead)
                        if start<=cue['start'] and (not lead or start<cue['start']):
                            pieces.append(dict(cue,start=start))
                    previous=max(previous,cue['end'])
                if not pieces:break
                features['transcript']=segment_words(media,model,pieces)
                if original!=hashlib.sha256(media.read_bytes()).digest():raise ValueError('stale_audio')
                response=subprocess.run(args,input=json.dumps(features).encode(),capture_output=True,timeout=30)
                if response.returncode:break
                extra=list(map(json.loads,response.stdout.splitlines()))
                for i,row in enumerate(extra):
                    if row['cue'] in ids and row['estimated_us'] is not None:
                        row['timing']='gap_speech_and_pause_review' if lead else 'isolated_speech_and_pause_review'
                        rows[i]=row
                        ids.remove(row['cue'])
    return rows

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('track',type=Path)
    p.add_argument('--wav',type=Path)
    p.add_argument('--packs',type=Path,help='Also require local English TinyASR to match every word and the onset')
    p.add_argument('--context',type=int,choices=(2,8),default=8)
    p.add_argument('--retry',action='store_true',help='Retry missing word counts inside exact cue windows')
    args=p.parse_args()
    if args.retry and not args.packs:p.error('--retry requires --packs')
    try:
        for row in detect(args.track,args.wav,args.context,speech_model(args.packs) if args.packs else None,retry=args.retry):print(json.dumps(row))
    except (ImportError,OSError,ValueError,KeyError,RuntimeError,EOFError,wave.Error,subprocess.SubprocessError):
        sys.exit('Detection failed. Use a plain English SRT/VTT and optional mono PCM16 WAV up to 180 seconds. Keep Original.')
