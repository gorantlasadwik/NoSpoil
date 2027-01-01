"""Extract and test the long-file fallback. No user media."""
import sys,subprocess,wave,tempfile,zipfile,json,hashlib
from pathlib import Path
lab=Path('research/lab').resolve()
with tempfile.TemporaryDirectory() as d:
    root=Path(d)
    with zipfile.ZipFile('build/NoSpoil-jobs-0.6.0.zip') as z:z.extractall(d)
    film=root/'long.wav'
    with wave.open(str(lab/'new.wav')) as src,wave.open(str(film),'wb') as dest:
        dest.setparams(src.getparams())
        data=src.readframes(src.getnframes())
        for _ in range(11):dest.writeframes(data)
    def run(src,mode,out):
        return subprocess.run([sys.executable,root/'film_draft.py',src,out,'--lang',mode,'--packs',lab],capture_output=True)
    long=root/'feature.wav'
    with wave.open(str(lab/'new.wav')) as src,wave.open(str(long),'wb') as dest:
        dest.setparams(src.getparams())
        sample=src.readframes(src.getnframes())
        quiet=bytes(len(sample))
        for n in range(273):dest.writeframes(sample if n in (0,90,180,272) else quiet)
    for src,mode in [(film,'en'),(long,'en'),(lab/'switch/1.wav','mixed'),(lab/'silence.wav','te')]:
        out=root/(src.stem+'-'+mode+'.draft.srt')
        result=run(src,mode,out)
        if mode=='te':
            assert result.returncode and not out.exists() and json.loads(result.stderr)['error']=='language_unconfirmed'
            print('PASS silence, no draft')
            continue
        assert result.returncode==0,result.stderr[-250:]
        meta=json.loads(out.with_suffix('.words.json').read_bytes())
        assert meta['original_digest']==hashlib.sha256(out.read_bytes()).hexdigest()
        assert meta['review_required'] and all(w['start']<w['end'] for w in meta['words'])
        assert all(a['end']<=b['start'] for a,b in zip(meta['words'],meta['words'][1:]))
        if mode=='en':
            if src==film:assert meta['words'][-1]['end']>210000000 and len(meta['regions'])==3
            else:
                assert meta['words'][-1]['end']>5450000000 and meta['regions'][-1]['end']==5460000000
                assert sum(r['words']>0 for r in meta['regions'])==4
            assert all(a['end']==b['start'] for a,b in zip(meta['regions'],meta['regions'][1:]))
        else:assert {'te','latin'}<={w['script'] for w in meta['words']}
        inspect=subprocess.run([root/'nospoil.exe','inspect',out],capture_output=True,check=True)
        assert run(src,mode,out).returncode==1
        print('PASS',mode,json.loads(result.stdout.splitlines()[-1]),'duration us',meta['regions'][-1]['end'],'Rust parse, ordered words, collision',flush=True)
