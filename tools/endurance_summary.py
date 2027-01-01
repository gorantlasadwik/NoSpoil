"""Validate both paced T08 logs. Preserve misses and capacity failures in the output."""
from pathlib import Path
from statistics import mean
import hashlib,json,math

EXPECTED={'rapid':4,'music':0,'whisper':1,'silence':0,'speech_music':1}

def summary(path):
    blob=path.read_bytes()
    meta,*minutes=map(json.loads,blob.splitlines())
    assert meta['runtime']=='0.3.0' and meta['threads']==1
    assert set(meta['inputs'])==set(EXPECTED)
    assert len(minutes)==meta['minutes']==120
    groups={}
    previous=0
    rotations=0
    for i,r in enumerate(minutes):
        k=r['kind']
        assert k==list(EXPECTED)[i%5] and r['minute']==i+1 and r['expected']==EXPECTED[k]
        assert r['missed']==max(0,r['expected']-len(r['hits'])) and len(r['hits'])<=r['words']
        assert r['wall_s']>=60*(i+1)-.001 and r['wall_s']>=previous
        assert r['rotations']>=rotations and 0<=r['forced']<=r['rotations']
        assert all(math.isfinite(r[key]) and r[key]>=0 for key in ('wall_s','late_s','slowest_s','rtf','rss','peak','flush_s'))
        previous,rotations=r['wall_s'],r['rotations']
        groups.setdefault(k,[]).append(r)
    assert previous>=7200 and rotations>=25
    per_signal={}
    for k,rows in groups.items():
        offsets=[r['drift_ms'] for r in rows if r['drift_ms'] is not None]
        assert len(rows)==24
        out=per_signal[k]=dict(expected_openings=24*EXPECTED[k],
            detected=sum(len(r['hits']) for r in rows),missing=sum(r['missed'] for r in rows),
            extra=sum(max(0,len(r['hits'])-r['expected']) for r in rows),
            emitted_words=sum(r['words'] for r in rows))
        if offsets:
            out.update(first_onset_min_ms=min(offsets),first_onset_max_ms=max(offsets),
                       first_onset_mean_abs_ms=round(mean(map(abs,offsets)),2),last_minus_first_ms=offsets[-1]-offsets[0])
    return dict(sha256=hashlib.sha256(blob).hexdigest(),platform=meta['platform'],minutes=len(minutes),
                scheduled_blocks=600*len(minutes),init_s=meta['init_s'],wall_s=previous,
                recognizer_rotations=rotations,forced_cuts=minutes[-1]['forced'],
                backwards=sum(r['backwards'] for r in minutes),
                mean_processing_rtf=round(mean(r['rtf'] for r in minutes),5),
                minutes_at_or_above_0_8=sum(r['rtf']>=.8 for r in minutes),
                slowest_block_s=max(r['slowest_s'] for r in minutes),
                max_schedule_lag_s=max(r['late_s'] for r in minutes),
                final_flush_s=minutes[-1]['flush_s'],peak_bytes=max(r['peak'] for r in minutes),
                peak_basis='process high-water mark' if meta['platform'].startswith('Windows') else 'maximum of minute samples',
                rss_at_15_bytes=minutes[14]['rss'],rss_at_120_bytes=minutes[-1]['rss'],
                rss_change_bytes=minutes[-1]['rss']-minutes[14]['rss'],per_signal=per_signal)

def main():
    folder=Path('evidence')
    quota=(folder/'slow-quota-07.txt').read_text().split()
    assert len(quota)==3 and int(quota[0])/int(quota[1])==.25 and int(quota[2])==2**30
    result={k:summary(folder/(k+'-07.jsonl')) for k in ['continuous','slow']}
    assert result['continuous']['platform'].startswith('Windows') and result['slow']['platform'].startswith('Linux')
    acoustic=json.loads((folder/'acoustic-07.json').read_bytes())
    assert {r['kind'] for r in acoustic}=={'silence','instrumental','whisper','rapid','speech_music'}
    assert all(r['status'] in {'draft_only','timing_conflict','weak_alignment'} for r in acoustic)
    assert all(r['status']!='draft_only' for r in acoustic if r['kind'] in ('silence','instrumental'))
    for key,value in result.items():
        print(key,{k:v for k,v in value.items() if k!='per_signal'})
        print(value['per_signal'])
    (folder/'endurance-07.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())

if __name__=='__main__':main()
