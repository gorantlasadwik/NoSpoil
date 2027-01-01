"""End-to-end draft generation, silence refusal, monotonicity and recognition in one run."""
import contextlib,io,types,tempfile
from switch_eval import *
import draft
def trials():
    for f,ref in clips():yield 'native',f,'te',ref
    for i,r in enumerate(cases()):yield 'switch',r[0],'mixed',r[1]
    yield 'legacy',lab/'te.wav','te','సాక్షి ఎవరు నా అక్క'
    yield 'legacy',lab/'mixed.wav','mixed','ఆ anonymous caller ఎవరో తెలుసా మన principal'
    yield 'quiet',lab/'silence.wav','mixed',''
rows=[]
with tempfile.TemporaryDirectory() as d:
 for case,file,mode,ref in trials():
    out=Path(d)/(file.stem+'.draft.srt')
    start=time.perf_counter()
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            draft.transcribe(types.SimpleNamespace(media=file,output=out,lang=mode,packs=lab))
        meta=json.loads(out.with_suffix('.words.json').read_bytes())
        assert meta['original_digest']==hashlib.sha256(out.read_bytes()).hexdigest()
        assert meta['language']==mode and meta['recognition']['review_required']
        method=meta['recognition']['method']
        with wave.open(str(file)) as f:duration=f.getnframes()/f.getframerate()
        end=0
        for w in meta['words']:
            assert end<=w['start']<w['end']<=duration*1e6+1,(case,file.stem,w['end'],duration)
            end=w['end']
        text=' '.join(block.splitlines()[2] for block in out.read_text('utf8').strip().split('\n\n'))
        if mode=='mixed':assert both(text)
    except ValueError as ex:
        assert not out.exists() and not out.with_suffix('.words.json').exists()
        if str(ex) not in ['language_unconfirmed','timing_conflict']:raise
        text='';method=str(ex)
    rows.append(dict(group=case,id=file.stem,method=method,elapsed=time.perf_counter()-start,**errors(ref,text)))
    if len(rows)%20==0:print(len(rows),flush=True)
report={}
for case in ['native','switch','legacy','quiet']:
 group=[r for r in rows if r['group']==case]
 report[case]=dict(n=len(group),drafts=sum(not r['empty'] for r in group),exact=sum(r['exact'] for r in group),
     wer=sum(r['word_errors'] for r in group)/max(1,sum(r['words'] for r in group)))
print(report)
Path('evidence/draft-check.json').write_text(json.dumps(dict(summary=report,rows=rows),indent=2))
assert report['quiet']['drafts']==0 and report['switch']['drafts']==24 and report['native']['drafts']==71
