"""Scoped evidence for the six PRD scenarios reopened in 0.6.0. Preserve failure counts."""
import json,hashlib
from pathlib import Path
e=Path('evidence')
def text(name):return (e/name).read_text('utf-8-sig')
def data(name):return json.loads(text(name))
def stream(name,key):
    items=list(map(json.loads,text(name).splitlines()))
    assert [r[key] for r in items]==list(range(1,121)),name
    rss='rss'
    return dict(audio_seconds=7200,wall_seconds=round(items[-1].get('wall',items[-1].get('elapsed_s')),2),
        rss_growth_MB=round((items[-1][rss]-items[14][rss])/1e6,2),peak_MB=round(max(r['peak'] for r in items)/1e6,2),
        worst_push_ms=round(1000*max(r.get('peak_push',r.get('max_push_s')) for r in items),2),
        observed={k:sum(r.get('who',r.get('hits',0)) for r in items if r['kind']==k) for k in sorted({r['kind'] for r in items})},
        expected={k:sum(r['expected'] for r in items if r['kind']==k) for k in sorted({r['kind'] for r in items})},
        max_opening_deviation_ms=round(max(abs(r.get('first_delta_s',r.get('delta')) or 0) for r in items)*1000,2),
        unmatched_non_speech_words=sum(r['words'] for r in items if r['kind'] in ('music','silence')))
def paired(rows):
    result={}
    for key in ('before','after'):
        total=lambda k:sum(r[key][k] for r in rows)
        result[key]=dict(items=len(rows),words=total('words'),errors=total('word_errors'),exact=total('exact'),
          WER=round(100*total('word_errors')/total('words'),2),CER=round(100*total('char_errors')/total('chars'),2),
          empty=total('empty'))
    return result
samples=data('indic-final.json')
combined={k:paired(samples[k]['rows']) for k in ['original','additional','third']}
combined['overall']=paired([r for sample in samples.values() for r in sample['rows']])
mixed=data('indic-mixed.json')
for name in ('switch','transfer'):
    combined[name]=paired([r for r in mixed if r['group']==name])
assert combined['overall']['after']['items']==133
assert text('player-boundary.txt').count('no stale paint')>=2
assert text('companion.txt').count('exact boundaries and backward seek')>=2
assert text('companion.txt').count('revoked authorization mid-cue')>=2
assert 'native track and controls through extension removal' in text('chrome-removal.txt')
assert 'terminate worker mid-caption' in text('resilience-latest.log')
assert 'no injection or provider attempt' in text('rights-live.txt')
assert text('rights-06.txt').count('blocked attach')==12
assert text('privacy06.txt').count('unique filename and text')==2
assert 'no residual staging' in text('privacy06.txt')
assert 'rollback and removal with user files intact' in text('journey.txt')
assert 'rollback, purge, project intact' in text('debian-06.txt')
assert hashlib.sha256(Path('build/nospoil-cli_0.6.0_amd64.deb').read_bytes()).hexdigest() in text('debian-06.txt')
assert text('dialogue-ui.txt').count('45 English negative controls')==2
acoustic=data('acoustic-06.json')
assert {r['kind'] for r in acoustic}=={'instrumental','rapid','silence','whisper','speech_music'}
assert all(r['spoken_words']==0 for r in acoustic if r['kind'] in ('instrumental','silence'))
trials=[stream('constrained-06.jsonl','minute'),stream('whisper-stress-06.jsonl','audio_min')]
result=dict(version='0.6.0',scope='Local, no human or platform qualification',speech=combined,
            single_cpu=trials,adverse=acoustic)
(e/'release-06.json').write_text(json.dumps(result,indent=2))
print('Paired Telugu',combined['overall'])
for r in trials:print(r)
print('PASS T06 T07 T10 T11 and T12 local evidence present. T08 measured on one device, slow-device replication outstanding.')
