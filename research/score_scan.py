"""Report actual classification uncertainty separately from localisation."""
from pathlib import Path
from evaluation import classification
import json,csv
e=Path('evidence')
labels=json.loads((e/'script-targets.json').read_bytes())
scripts=list(csv.DictReader(Path('research/review30.tsv').open(encoding='utf8'),delimiter='\t'))
expected={(r['group'],r['intent']):len(r['setup'].split()) for r in scripts}
rows=[]
for r in map(json.loads,(e/'detection-predictions.jsonl').read_text().splitlines()):
    t=labels[r['id']]
    assert t['source_sha256']==r['sha256']
    label=t['script_intent']
    predicted=r['review']['label']
    rows.append(dict(id=r['id'],label=label,prediction=None if predicted=='unknown' else predicted,
                     word=expected[t['group'],label],predicted_word=r['review']['word'],probabilities=None))
assert len(rows)==30
report=classification(rows)
report['boundary_alone_exact']=sum(row['predicted_word']==row['word'] for row in rows if row['label']!='ordinary')
report['script_only']=True
report['qualifies']=False
print(json.dumps(report))
(e/'detection-class.json').write_text(json.dumps(report,indent=2))
