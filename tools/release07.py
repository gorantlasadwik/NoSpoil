"""Reconcile primary release records. Run after testing the four packages and Debian CLI.
This is a consistency check. It cannot independently annotate cues or approve a live feature.
"""
from pathlib import Path
import hashlib,json
from endurance_summary import main as endurance
e=Path("evidence")
def read(p):return (e/p).read_text(encoding="utf-8-sig")
def obj(p):return json.loads(read(p))
def rows(p):return list(map(json.loads,read(p).splitlines()))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def counts(data):
    result={}
    for key in ['before','after']:
        r={k:sum(x[key][k] for x in data) for k in ['words','word_errors','chars','char_errors','empty','exact']}
        r['wer']=r['word_errors']/r['words']
        r['cer']=r['char_errors']/r['chars']
        result[key]=r
    return {'n':len(data),**result}
def main():
    endurance()
    out={'version':'0.7.0','automatic_retiming_qualified':False,'independent_labels':False}
    speech=obj('indic-validation-07.json')
    groups={k:v['rows'] for k,v in speech.items() if isinstance(v,dict)}
    clips=[r for g in groups.values() for r in g]
    assert len(clips)==len({r['file'] for r in clips})==412
    out['te_total']=counts(clips)
    out['te_groups']={k:counts(g) for k,g in groups.items()}
    for k,stats in out['te_groups'].items():
        for v in ('before','after'):
            assert stats[v]['wer']==speech[k]['summary'][v]['wer']
    mixed=obj('indic-mixed-07.json')
    assert len(mixed)==48
    out['mixed']={g:counts([r for r in mixed if r['group']==g]) for g in ('switch','transfer')}
    extra=obj('mixed-validation-07.json')
    out['mixed']['additional']=counts(extra['cases'])
    out['mixed']['single_language_controls']=extra['script_controls']
    assert len(extra['cases'])==30
    challenge=obj('dialogue-revised-07.json')
    checks=rows('transfer-revised-07.jsonl')+rows('dialogue-new-revised-07.jsonl')
    assert not any(x['misses'] or x['falseAlerts'] for x in [challenge]+checks)
    out['authored_cases']=challenge['positives']+challenge['ordinary']+sum(r['positive']+r['ordinary'] for r in checks)
    assert out['authored_cases']==225 and obj('guardrails-07.json')['builtInRules']==105
    cap=obj('caption-matrix-07.json')
    records={r['url']:r for r in cap['rows']}
    assert len(records)==cap['distinct_files']
    assert sum('cues' in r for r in records.values())==cap['parsed']
    assert sum(r.get('cues',0) for r in records.values())==cap['cues']
    out['publisher']={k:v for k,v in cap.items() if k!='rows'}
    for trial,signal in [('journey','rollback and removal with user files intact'),
        ('host-recovery','"unchanged": true'),('libvlc','match_resumed=True'),
        ('mpv','PASS'),('kodi','PASS Kodi lifecycle'),('vlc','PASS VLC removal'),
        ('jellyfin','PASS original media'),('plex','PASS original media'),('debian','rollback, purge, project intact')]:
        assert signal in read(trial+'-07.'+('jsonl' if trial=='host-recovery' else 'txt')),trial
    assert read('extension-07.txt').count('PASS same extension ID')==2
    assert read('dialogue_ui-07.txt').count('45 English negative controls')==2
    assert all(not r['violations'] for r in obj('axe-07.json').values())
    cancels=rows('cancel-07.jsonl')
    assert cancels[-1]['retry_draft_parsed'] and cancels[-1]['batch_resumed']==100
    assert len(cancels)==6 and all(not r['incomplete'] for r in cancels[:-1])
    out['cancellation']={key:max(r[key] for r in cancels[:-1]) for key in ('ack_ms','worker_return_ms')}
    packages={}
    for kind in ('desktop','extension','companion','jobs'):
        p=Path('build')/f'NoSpoil-{kind}-0.7.0.zip'
        sha=packages[p.name]=digest(p)
        assert sha in read('packages-07.txt')
        if kind!='jobs':assert sha in read('journey-07.txt' if kind=='desktop' else 'extension-07.txt')
    p=Path('build/nospoil-cli_0.7.0_amd64.deb')
    packages[p.name]=digest(p)
    assert digest(p) in read('debian-07.txt')
    out['packages']=packages
    (e/'release-07.json').write_bytes((json.dumps(out,indent=2)+'\n').encode())
    print('PASS current package digests, host and browser evidence, speech scores and both endurance records')
if __name__=='__main__':main()
