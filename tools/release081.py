"""Reconcile 0.8.1 records against the release files. Does not run the experiments."""
from pathlib import Path
import hashlib
import json

root=Path('evidence')
def read(name):
    return json.loads((root/name).read_bytes())
def lines(name):
    return [json.loads(row) for row in (root/name).read_text('utf-8-sig').splitlines()]
def check(name):
    text=(root/name).read_text('utf-8-sig')
    assert 'Traceback' not in text and 'Users\\' not in text and 'PASS' in text,name
    return text

out=dict(version='0.8.1',engine='0.8.0',independent_review=False,automatic_timing_qualified=False)
assets=out['packages']={}
docs=read('documentation-081.json')
for kind in ['desktop','extension','companion','jobs']:
    name=f'NoSpoil-{kind}-0.8.1.zip'
    digest=hashlib.sha256((Path('build')/name).read_bytes()).hexdigest()
    assert digest in (root/'packages-081.txt').read_text()
    row,=[item for item in docs if item['name']==name]
    assert digest==row['final'] and set(row['changed'])<={'README.md','companion.md'}
    if kind=='jobs':
        assert digest==read('pipe-081.json')['package']
    else:
        assert digest in check('finder-081.txt')
        assert row['original'] in check('online-081.txt')
        assert digest in check('journey-081.txt' if kind=='desktop' else 'extension-081.txt')
    assets[name]=digest
assert len(read('references-081.json'))==43
assert len(read('axe-081.json'))==5 and all(not v['violations'] for v in read('axe-081.json').values())
assert all(not r['violations'] and r['scroll']<=r['viewport'] for r in read('lookup-axe-081.json'))
for channel in ('chrome','msedge'):
    assert 'sole playing same-origin frame' in check('companion-'+channel+'-081.txt')
assert check('rights-081.txt').count('blocked attach')==12
assert 'no injection' in check('rights-live-081.txt')
assert check('online-081.txt').count('live no query before consent')==6
catalog=check('catalog-live-081.txt')
for name in ['blender Sintel','blender Tears of Steel','commons Big Buck Bunny',
             'nasa We Are Going','archive Inane Debates','tsdb Sintel']:
    assert catalog.count(name)==2
out['public_catalogs']=5
out['keyed_providers_qualified']=False
out['playback']={}
for host in ['edge','loaded']:
    player=read('playback-'+host+'-081.json')
    assert not player['missed'] and len(player['observations'])==1100
    assert player['p95_abs_ms']<=80 and player['p99_abs_ms']<=150
    assert len(player['seek_ms'])==10 and max(player['seek_ms'])<=250
    out['playback'][player['channel']]={k:player[k] for k in
         ['version','missed','p95_abs_ms','p99_abs_ms','seek_ms','process_start_to_picker_ms']}
assert len(lines('clock-081.jsonl'))==2
for item in lines('clock-081.jsonl'):
    assert item['normal']==5 and item['resumed'] and item['paused_and_restored'] and not item['errors']
rows=lines('mixed-081.jsonl')
assert len(rows)==158
changed=[]
for before,after in zip(lines('mixed-08.jsonl'),rows,strict=True):
    assert all(before[k]==after[k] for k in ('group','id','sha256'))
    if before!=after:changed.append([before['group'],before['id']])
assert changed==[['additional',11]]
out['mixed']={}
for label,groups,n in [('prior',('transfer','switch','additional'),78),('extra',('extra',),20)]:
    subset=[r['current'] for r in rows if r['group'] in groups]
    assert len(subset)==n and not any(r['empty'] for r in subset)
    totals={k:sum(row[k] for row in subset) for k in ('words','word_errors','chars','char_errors','exact','empty')}
    out['mixed'][label]=dict(cases=n,**totals,wer=totals['word_errors']/totals['words'])
assert out['mixed']['prior']['word_errors']==153
controls=[r for r in rows if r['group'].endswith('_only')]
assert len(controls)==60 and all(r['method']=='abstain' for r in controls)
extra=lines('controls-081.jsonl')
assert len(extra)==142 and len({r['index'] for r in extra})==142
assert not {r['sha256'] for r in controls}&{r['sha256'] for r in extra}
out['additional_telugu_controls']=dict(cases=len(extra),candidates=sum(r['method']!='abstain' for r in extra),
                                        opening_retries_accepted=sum(bool(r.get('rechecked')) for r in extra))
number=lines('number-081.jsonl')
assert [r['refused'] for r in number]==[True,True,False,False,True,True]
assert {r['worker'] for r in number[2:4]}=={'draft','film_draft'}
for r in number[2:4]:
    assert r['package']==assets['NoSpoil-jobs-0.8.1.zip'] and r['collision_refused'] and r['digits_intact'] and r['parsed']
cancels=lines('cancel-081.jsonl')
assert len(cancels)==6 and cancels[-1]['batch_resumed']==100
assert all(x['under_target'] and not x['incomplete'] for x in cancels[:-1])
pipe=out['pipe']=read('pipe-081.json')
assert pipe['blocks']==250 and pipe['target_words']==4 and pipe['first_preview_s']<pipe['first_commit_s']
from endurance081 import measure
assert measure(root/'paced-120-081.jsonl')==read('endurance-081.json')
assert check('rebuild-081.txt').count('PASS byte-identical archive')==4
out['catalog_files']={k:v for k,v in read('caption-matrix-081.json').items() if k!='rows'}
(root/'release-081.json').write_bytes((json.dumps(out,indent=2)+'\n').encode())
print('PASS 0.8.1 packages, permission limits, 158 mixed and single-language cases, 142 controls, catalog and playback checks')
