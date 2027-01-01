import csv,statistics,json
from pathlib import Path
rows=list(csv.DictReader(Path('evidence/blood.csv').read_text().splitlines()))
report={}
for engine in ['./rust-test','./blood-test']:
    tests=[r for r in rows if r['engine']==engine]
    assert len(tests)==41 and all(int(r['result'])==(0 if r['phase']=='invalid' else 12500000) for r in tests)
    samples=[int(r['elapsed_ns'])/1e6 for r in tests if r['phase']=='warm-cache']
    report[engine]=dict(cache_warm_median_ms=statistics.median(samples),p95_ms=sorted(samples)[28],variance=statistics.variance(samples),peak_kib=max(int(r['peak_kib']) for r in tests),binary_bytes=int(tests[0]['exe_size']))
print(report)
Path('evidence/blood.json').write_text(json.dumps(report,indent=2))
jobs=list(csv.DictReader(Path('evidence/jobs.csv').read_text().splitlines()))
groups={}
for engine in ('direct','./rust-test','./blood-test'):
    data=[r for r in jobs if r['engine']==engine and r['phase']=='warm-cache']
    assert len(data)==30
    samples=[int(r['elapsed_ns'])/1e6 for r in data]
    groups[engine]=dict(median_ms=statistics.median(samples),p95_ms=sorted(samples)[28],variance=statistics.variance(samples),peak_kib=max(int(r['peak_kib']) for r in data))
print(groups)
Path('evidence/jobs.json').write_text(json.dumps(groups,indent=2))
