"""Check the published measurements against the local Windows packages."""
from pathlib import Path
import json
import hashlib
import zipfile

root = Path("evidence")
def read(name):
    return json.loads((root/name).read_bytes())

def rows(name):
    return [json.loads(r) for r in (root/name).read_bytes().splitlines()]

packages = {}
for line in (root/'packages-082.txt').read_text().splitlines():
    path, digest = line.split()
    name = path.replace(chr(92),'/').split('/')[-1]
    assert hashlib.sha256((Path('build')/name).read_bytes()).hexdigest()==digest
    packages[name] = digest
assert len(packages)==4
before = read('release-081.json')['packages']
assert {k:v for k,v in before.items() if '-jobs-' not in k}.items() <= packages.items()
jobs = 'NoSpoil-jobs-0.8.2.zip'
with zipfile.ZipFile('build/'+jobs) as z:
    assert z.read('streaming.py')==Path('tools/streaming.py').read_bytes()
for name in ('pipe-normal','pipe-phrases'):
    r = read(name+'-082.json')
    assert r['package']==packages[jobs] and r['target_words']==4
    assert r['no_opt_in_refused'] and r['truncated_sample_refused']
    assert (r['previews']==0)==r['phrases']==('phrases' in name)
if Path('build/previous/NoSpoil-jobs-0.8.1.zip').exists():
    prior = Path('build/previous/NoSpoil-jobs-0.8.1.zip')
    assert hashlib.sha256(prior.read_bytes()).hexdigest()==before[prior.name]
    with zipfile.ZipFile(prior) as old, zipfile.ZipFile('build/'+jobs) as new:
        assert old.namelist()==new.namelist()
        assert {n for n in old.namelist() if old.read(n)!=new.read(n)}=={'streaming.py','README.md'}
records = rows('number-082.jsonl')
assert len(records)==6 and sum(r['refused'] for r in records)==4
for r in records[2:4]:
    assert r['package']==packages[jobs] and r['digits_intact'] and r['collision_refused'] and r['parsed']
cancellation = rows('cancel-082.jsonl')
assert cancellation[-1]['batch_resumed']==100 and cancellation[-1]['source_preserved']
assert all(r['under_target'] and not r['incomplete'] for r in cancellation[:-1])
report = dict(version='0.8.2', engine='0.8.0', editor='0.8.1', automatic=False, packages=packages)
dense = []
baseline = read('normal19-082.json')
assert baseline['status']=='decoder_overrun' and baseline['processed']<1100
for name in ('phrases19-082.json','phrases19-repeat-082.json','phrases19-final-082.json'):
    r = read(name)
    assert r['cpu']==baseline['cpu']==[19] and r['threads']==baseline['threads']==1
    assert r['input_sha256']==baseline['input_sha256']==json.loads(Path('docs/dense-08.json').read_bytes())['cpu19-one']['input_sha256']
    assert r['packets']==r['processed']==1100 and r['status']=='complete' and r['elapsed']>=110
    assert r['experiment']=='phrases' and r['queue']<=20 and r['rtf']<.8 and not r['automatic']
    assert [w[0].casefold().strip('.!?') for w in r['words']]=='who was the witness it was my sister'.split()*32
    delays = sorted(w[-1] for w in r['words'])
    dense.append(dict(words=len(delays), rtf=r['rtf'], peak_queue=r['queue'], p95_s=delays[243], max_s=max(delays)))
report['dense'] = dense
report['telugu'] = read('phrase-te-082.json')['summary']
assert all(k['n']==71 for k in report['telugu'].values())
for key,n in [('short',71), ('extended',172)]:
    result = read(f'windows-{key}-082.json')
    for group in ['short','selected']:
        assert result['summary'][group]['n']==n
        assert [r['id'] for r in result['rows'][group]]==[r['id'] for r in result['rows']['short']]
    report['telugu_'+key] = result['summary']
stress = rows('endurance-082.jsonl')
final = stress.pop()
assert not final['paced'] and final['samples']==7200*16000 and len(stress)==120
assert all(r['minute']==i and r['expected']==len(r['hits']) for i,r in enumerate(stress,1))
assert sum(r['expected'] for r in stress)==144
report['accelerated'] = dict(**final,targets=144,forced=stress[-1]['forced'],peak_sampled_rss=max(r['rss'] for r in stress),
                             growth_bytes=stress[-1]['rss']-stress[14]['rss'])
assert report['accelerated']['growth_bytes']<100000000
print(json.dumps(report,indent=2))
