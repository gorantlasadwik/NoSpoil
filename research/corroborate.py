"""Evaluate real short English recognition, plus a swapped-dialogue control."""
from pathlib import Path
from collections import Counter
import sys,json,time
sys.path.insert(0,'tools')
from detect import detect,speech_model
lab=Path('research/lab')
retry='--retry' in sys.argv
model=speech_model(lab)
cases=lab/'review30'
paths=sorted(cases.glob('??????????????.srt'))
assert len(paths)==30
report=[]
for i,path in enumerate(paths):
    for swapped in (False,True):
        chosen=paths[(i+int(swapped))%len(paths)]
        if swapped and chosen.read_bytes().splitlines()[-1]==path.read_bytes().splitlines()[-1]:
            chosen=paths[(i+2)%len(paths)]
        if swapped:assert chosen.read_bytes().splitlines()[-1]!=path.read_bytes().splitlines()[-1]
        start=time.monotonic()
        row=detect(path,chosen.with_suffix('.wav'),8,model,retry=retry)[1]
        assert 'sister' not in json.dumps(row)
        report.append(dict(id=path.stem,swapped=swapped,ms=round(1000*(time.monotonic()-start)),**row))
Path('evidence/speech-retry.jsonl' if retry else 'evidence/speech-review.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in report))
labels=json.loads(Path('evidence/script-targets.json').read_bytes())
for swap in [False,True]:
    rows=[r for r in report if r['swapped']==swap]
    print('swapped',swap,Counter(r['timing'] for r in rows))
    for r in rows:
        if r['estimated_us'] is not None:
            t=labels[r['id']]
            assert not swap and t['script_intent']!='ordinary' and abs(r['estimated_us']/1000-t['inserted_ms'])<=150
