"""Stress the frozen router with previously unused Telugu clips and shorter switch gaps."""
from switch_eval import *
from multilingual import choose,script
import statistics
m=tinyasr.Model(pack(lab,'te'),vad=pack(lab,'vad'),offline=True,threads=1)
english=list(csv.DictReader(Path('research/review30.tsv').open(encoding='utf8'),delimiter='\t'))
native=list(clips())
rows=[]
for i in range(24):
    file,te=native[12+i//2 if i%2==0 else -13-i//2]
    j=24+i%6
    f=lab/'review30'/f'{j}-prior.wav'
    a,b=audio(file),audio(f)
    left,right=te,english[j]['prior']
    want='latin'
    if i%4>=2:a,b,left,right,want=b,a,right,left,'te'
    gap=(0,60,240)[i%3]
    pad=lambda ms:np.zeros(ms*16,dtype='<i2')
    offset=350+len(a)/16+gap
    path=lab/'switch'/f'transfer-{i}.wav'
    path.parent.mkdir(exist_ok=True)
    with wave.open(str(path),'wb') as w:
        w.setparams((1,2,16000,0,'NONE',''))
        w.writeframes(np.concatenate((pad(350),a,pad(gap),b,pad(350))).tobytes())
    ref=left+' '+right
    direct=m.transcribe(path,language='te').text
    start=time.monotonic()
    delta=None
    try:
        words,meta=choose(path,m,'mixed')
        text=''.join((' ' if k and not t.join else '')+t.text for k,t in enumerate(words))
        reason=meta['method']
        first=next((t for t in words if script(t.text)==want),None)
        if first:delta=round(first.start*1000-offset)
    except ValueError as ex:
        if str(ex)!='language_unconfirmed':raise
        text='';reason=str(ex)
    rows.append(dict(id=i,gap=gap,first_other_script_ms=delta,method=reason,
                     elapsed=time.monotonic()-start,direct_both=both(direct),both=both(text),
                     direct_errors=errors(ref,direct)['word_errors'],**errors(ref,text)))
    if i%6==5:print(i+1,flush=True)
deltas=[abs(r['first_other_script_ms']) for r in rows if r['first_other_script_ms'] is not None]
tot=lambda k:sum(r[k] for r in rows)
result=dict(n=len(rows),both=tot('both'),direct_both=tot('direct_both'),wer=tot('word_errors')/tot('words'),
            direct_wer=tot('direct_errors')/tot('words'),exact=tot('exact'),refusals=tot('empty'),
            median_switch_abs_ms=statistics.median(deltas) if deltas else None,within150=sum(x<=150 for x in deltas))
print(result)
Path('evidence/switch-transfer.json').write_text(json.dumps(dict(summary=result,rows=rows),indent=2))
