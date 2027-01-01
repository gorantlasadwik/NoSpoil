"""Two verified packs on identical (unaltered) mixed source clips."""
from switch_eval import *
from multilingual import choose,decode,refine_english
te,en=[tinyasr.Model(pack(lab,k),vad=pack(lab,'vad'),offline=True,threads=1) for k in ('te','en')]
english=list(csv.DictReader(Path('research/review30.tsv').open(encoding='utf8'),delimiter='\t'))
native=list(clips())
def inputs():
    for i in range(24):
        ref=native[i//2 if i%2==0 else -1-i//2][1]
        phrase=english[i]['prior']
        yield 'switch',lab/'switch'/f'{i}.wav',(phrase+' '+ref if i%4>=2 else ref+' '+phrase)
    for i in range(24):
        ref=native[12+i//2 if i%2==0 else -13-i//2][1]
        phrase=english[24+i%6]['prior']
        yield 'transfer',lab/'switch'/f'transfer-{i}.wav',(phrase+' '+ref if i%4>=2 else ref+' '+phrase)
def sentence(ws):
    return ''.join((' ' if i and not w.join else '')+w.text for i,w in enumerate(ws))
if __name__=='__main__':
 rows=[]
 for group,path,ref in inputs():
    try:
        words,meta=choose(path,te,'mixed')
        updated,n=refine_english(decode(path),words,en)
        assert all(a.end<=b.start for a,b in zip(updated,updated[1:]))
    except ValueError as e:
        if str(e)!='language_unconfirmed':raise
        words=updated=[];n=0
    rows.append(dict(group=group,id=path.stem,refined=n,before=errors(ref,sentence(words)),after=errors(ref,sentence(updated))))
    if len(rows)%24==0:
        for version in ['before','after']:
            batch=[r[version] for r in rows[-24:]]
            print(group,version,[sum(t[k] for t in batch) for k in ['word_errors','words','char_errors','exact','empty']],flush=True)
 Path('evidence/dual-short.json').write_text(json.dumps(rows,indent=2))
