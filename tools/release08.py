"""Audit the published release observations without generating new measurements."""
from pathlib import Path
import hashlib, json
e=Path('evidence')
def lines(p):return [json.loads(s) for s in (e/p).read_text('utf-8-sig').splitlines()]
def read(p):return json.loads((e/p).read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    out=dict(version='0.8.0',automatic_timing_qualified=False,independent_review=False)
    out['packages']={}
    for kind in ['desktop','extension','companion','jobs','debian']:
        name=f'NoSpoil-{kind}-0.8.0.zip' if kind!='debian' else 'nospoil-cli_0.8.0_amd64.deb'
        record={'desktop':'journey-08.txt','debian':'debian-08.txt','jobs':'pipe-08.json'}.get(kind,'extension-08.txt')
        digest=sha(Path('build')/name)
        assert digest in (e/record).read_text('utf8')
        if kind!='debian':assert digest in (e/'packages-08.txt').read_text('utf8')
        out['packages'][name]=digest
    rows=lines('mixed-08.jsonl')
    assert len(rows)==len(set((r['group'],r['id']) for r in rows))==158
    out['mixed']={}
    for group,n in [('additional',30),('switch',24),('transfer',24),('extra',20),('te_only',30),('en_only',30)]:
        cases=[r for r in rows if r['group']==group]
        assert len(cases)==n
        if group.endswith('_only'):
            assert all(r['method']=='abstain' for r in cases)
            out['mixed'][group]=dict(cases=n,mixed_drafts=0)
            continue
        stats=out['mixed'][group]=dict(cases=n)
        for field in ('previous','current'):
            if field=='previous' and group=='extra':continue
            totals={k:sum(r[field][k] for r in cases) for k in ('word_errors','words','empty','exact','char_errors','chars')}
            stats[field]=dict(**totals,wer=totals['word_errors']/totals['words'])
    checks=[read('challenge07-08.txt'),read('context08-08.txt'),*lines('eval07-08.txt'),*lines('answer07-08.txt')]
    assert all(r.get('misses',r.get('missed'))==[] and r['falseAlerts']==[] for r in checks)
    out['authored_cases']=sum(r.get('positive',r.get('positives'))+r['ordinary'] for r in checks)
    assert out['authored_cases']==289
    clocks=lines('clock-08.jsonl')
    assert {r['browser'] for r in clocks}=={'msedge','chrome'}
    for r in clocks:
        old=read('clock-baseline-'+r['browser']+'-08.jsonl')
        assert old['normal']==0 and 'ORIGINAL RESTORED' in old['status']
        assert r['normal']==5 and r['paused_and_restored'] and r['resumed'] and not r['errors']
        assert not r['probe']['stale'] and r['probe']['altered']>=2
    for label in ('loaded','edge'):
        r=read('playback-'+label+'-08.json')
        assert not r['missed'] and len(r['observations'])==1100
        assert r['p95_abs_ms']<=80 and r['p99_abs_ms']<=150 and len(r['seek_ms'])==10 and max(r['seek_ms'])<=250
        out[label]={k:r[k] for k in ('version','missed','p95_abs_ms','p99_abs_ms','seek_ms')}
    axe=read('axe-08.json')
    assert len(axe)==5 and not any(r['violations'] for r in axe.values())
    cancels=lines('cancel-08.jsonl')
    assert len(cancels)==6 and cancels[-1]['batch_resumed']==100
    assert all(r['under_target'] and not r['incomplete'] for r in cancels[:-1])
    out['pipe']=read('pipe-08.json')
    assert out['pipe']['first_preview_s']<out['pipe']['first_commit_s']
    for name in ('paced-initial-08','paced-08'):
        header,*mins,final=lines(name+'.jsonl')
        assert len(mins)==header['minutes']==5
        assert all(r['sha256']==lines('continuous-07.jsonl')[0]['inputs'][r['kind']] for r in mins)
        assert [len(m['hits']) for m in mins]==[4,0,1,0,1]
        assert all(not m['words'] for m in mins if not m['expected'])
        assert final['blocks']==3000 and not final['automatic'] and final['rotations']==1
        out[name]={k:v for k,v in final.items() if k not in ('events','previews')}
        out[name]['max_commit_delay_s']=max(x['delay'] for x in final['events'])
        if name=='paced-08':
            assert final['previews']
            out[name]['preview_updates']=len(final['previews'])
    (e/'release-08.json').write_bytes((json.dumps(out,indent=2)+'\n').encode())
    print('PASS release package, playback, cancellation, mixed speech and streaming observations')
if __name__=='__main__':main()
