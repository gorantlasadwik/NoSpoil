"""Unsegmented script controls. Predictions are sealed before target labels are loaded."""
import json,sys,hashlib,subprocess as sp,tempfile,statistics
from pathlib import Path
sys.path.insert(0,'tools')
from detect import detect
lab=Path('research/lab/review30')
exe=Path('target/release/nospoil.exe')
def run(*args):
    r=sp.run([exe,*args],capture_output=True,check=True)
    return [json.loads(row) for row in r.stdout.splitlines()]
predictions=[]
def predict():
    for track in sorted(lab.glob('??????????????.srt')):
        data=track.read_bytes()
        row=detect(track,track.with_suffix('.wav'),8)[1]
        assert row['cue']==2 and row['review']['probability'] is None
        word=row['review']['word']
        mark=row['estimated_us']
        saved=None
        if mark is not None:
            with tempfile.TemporaryDirectory() as tmp:
                project=Path(tmp)/'check.json'
                output=Path(tmp)/'check.srt'
                run('project',track,project,'v1','en',f'2:{word}:{mark}')
                run('export',track,project,output)
                src=run('inspect',track)
                dst=run('inspect',output)
                assert len(dst)==4 and dst[1]['start']==src[1]['start'] and dst[2]['end']==src[1]['end']
                assert dst[1]['end']==dst[2]['start']==mark
                assert dst[1]['words']==word and dst[1]['words']+dst[2]['words']==src[1]['words']
                saved=hashlib.sha256(output.read_bytes()).hexdigest()
        assert track.read_bytes()==data
        predictions.append(dict(id=track.stem,sha256=hashlib.sha256(data).hexdigest(),output=saved,**row))
    assert len(predictions)==30
    Path('evidence/detection-predictions.jsonl').write_text(''.join(json.dumps(row)+'\n' for row in predictions))
def score():
    import csv
    targets=json.loads(Path('evidence/script-targets.json').read_bytes())
    scripts=list(csv.DictReader(Path('research/review30.tsv').open(encoding='utf8'),delimiter='\t'))
    answers={(r['group'],r['intent']):len(r['setup'].split()) for r in scripts}
    errors=[];false=bad=positives=skips=0;early=0;original=0
    for r in predictions:
        t=targets[r['id']]
        assert r['sha256']==t['source_sha256']
        mark=r['estimated_us']
        if t['script_intent']=='ordinary':
            false+=int(mark is not None)
            continue
        positives+=1
        original+=t['inserted_ms']-4000
        if mark is None:
            skips+=1
            early+=t['inserted_ms']-4000
        elif r['review']['word']!=answers[t['group'],t['script_intent']]:
            bad+=1
            early+=t['inserted_ms']-4000
        else:
            delta=mark//1000-t['inserted_ms']
            errors.append(delta)
            early+=max(0,-delta)
    result=dict(script_only=True,independent_annotations=0,qualifies=False,positives=positives,ordinary=len(predictions)-positives,incorrect_ordinary=false,wrong_boundary=bad,abstained_positive=skips,verified_exports=sum(r['output'] is not None for r in predictions),signed_errors_ms=errors,original_early_ms=original,estimated_early_ms=early,median_absolute_ms=statistics.median(map(abs,errors)) if errors else None)
    Path('evidence/detection-score.json').write_text(json.dumps(result,indent=2))
    print(result)
    assert false==bad==0 and len(errors)>=12 and max(map(abs,errors))<=150
if __name__=='__main__':
    predict()
    score()
