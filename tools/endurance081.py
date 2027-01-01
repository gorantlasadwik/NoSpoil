"""Audit the paced Windows preview replay. Only complete logs are admissible."""
from pathlib import Path
import json
import math
import statistics
import sys

def measure(log):
    header,*rows,result=[json.loads(s) for s in log.read_text('utf-8-sig').splitlines()]
    hashes=json.loads(Path("evidence/continuous-07.jsonl").read_bytes().splitlines()[0])['inputs']
    assert len(rows)==header['minutes']==120 and header['threads']==2
    assert result['blocks']==72000 and result['elapsed']>=7200
    assert not result['automatic'] and result['rotations']>=25
    assert 0<result['peak_queue']<=20 and result['max_age_s']<=2
    targets=[('rapid',4),('music',0),('whisper',1),('silence',0),('speech_music',1)]
    for i,row in enumerate(rows):
        k,n=targets[i%len(targets)]
        assert row['minute']==i+1 and row['sha256']==hashes[k] and row['kind']==k
        assert row['expected']==n==len(row['hits']) and (n or row['words']==0)
        assert all(60*i<=t<60*(i+1) for t in row['hits'])
    def delays(updates):
        values=sorted(r['delay'] for r in updates if r['count'])
        assert values and all(math.isfinite(v) and v>=0 for v in values)
        return dict(count=len(values),median_s=statistics.median(values),
                    p95_s=values[math.ceil(.95*len(values))-1],maximum_s=max(values))
    growth=rows[-1]['rss']-rows[14]['rss']
    peak=max(row['rss'] for row in rows)
    assert sum(r['count'] for r in result['events'])==sum(row['words'] for row in rows)
    assert all(a['block']<=b['block'] for a,b in zip(result['events'],result['events'][1:]))
    return dict(**header,**{k:v for k,v in result.items() if k not in ('events','previews')},
                hits=sum(len(r['hits']) for r in rows),expected=144,peak_sampled_rss=peak,
                growth_bytes=growth,memory_target_met=growth<100000000 and peak<2000000000,
                rtf_target_met=result['rtf']<.8,live_qualified=False,
                last_word_of_commit=delays(result['events']),
                last_word_of_nonempty_preview=delays(result['previews']))
if __name__=='__main__':
    print(json.dumps(measure(Path(sys.argv[1])),indent=2))
