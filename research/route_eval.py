"""Paired whole-track vs two-pass mixed-language testing with refusals in the denominator."""
from switch_eval import *
from multilingual import choose,script,scripts
m=tinyasr.Model(pack(lab,'te'),vad=pack(lab,'vad'),offline=True,threads=1)
rows=[]
for path,ref,gap,duration in cases():
    start=time.monotonic()
    try:
        words,meta=choose(path,m,'mixed')
        text=''.join((' ' if i and not w.join else '')+w.text for i,w in enumerate(words))
        reason=meta['method']
    except ValueError as ex:
        if str(ex)!='language_unconfirmed':raise
        text='';reason=str(ex)
    elapsed=time.monotonic()-start
    rows.append(dict(id=path.stem,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),gap_ms=gap,seconds=duration,
        elapsed=elapsed,both_scripts=both(text),method=reason,**errors(ref,text)))
    print(path.stem,reason,len(norm(text)),rows[-1]['word_errors'],flush=True)
for original,row in zip(json.loads(Path('evidence/switch-te.json').read_bytes())['rows'],rows,strict=True):
    assert original['sha256']==row['sha256']
result=summary(rows)
result['both_scripts']=sum(r['both_scripts'] for r in rows)
print(result)
Path('evidence/switch-two-pass.json').write_text(json.dumps(dict(summary=result,rows=rows),indent=2))
