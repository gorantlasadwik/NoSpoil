"""E01 protocol scoring and E02/E03 counterbalancing. Does not generate human data."""
import csv,math,json,collections,statistics,random,sys
from pathlib import Path
def divide(x,n):return x/n if n else None
def percentile(samples,p):
    return sorted(samples)[max(0,math.ceil(len(samples)*p)-1)] if samples else None
def schedule(n,scenes):
    if n<12 or n>20 or not scenes or len(scenes)!=len(set(scenes)):raise ValueError("pilot design")
    for i in range(n):
        clips=scenes[:]
        random.Random(741+i//2).shuffle(clips)
        for j,clip in enumerate(clips):yield [i+1,j+1,clip,('original','edited')[(i+j)%2]]
def metrics(rows):
    reveals=[r for r in rows if r['reveal']]
    ordinary=[r for r in rows if not r['reveal']]
    edits=[r for r in rows if r['edited']]
    eligible=[r for r in reveals if r['eligible']]
    residual=[r['visible_ms']-r['onset_ms'] for r in reveals if r['visible_ms'] is not None]
    automatic=[r['visible_ms']-r['onset_ms'] for r in reveals if r['edited'] and r['visible_ms'] is not None]
    return dict(n=len(rows),exposure_ms=sum(max(0,-d) for d in residual) if reveals and len(reveals)==len(residual) else None,
                changed_ordinary=divide(sum(r['edited'] for r in ordinary),len(ordinary)),
                incorrect_ordinary=divide(sum(r['edited'] and not r['correct'] for r in ordinary),len(ordinary)),
                useful=divide(sum(r['correct'] for r in edits),len(edits)),
                coverage=divide(sum(r['edited'] for r in eligible),len(eligible)),
                median_abs_ms=statistics.median(map(abs,automatic)) if automatic else None,
                p95_abs_ms=percentile(list(map(abs,automatic)),.95),delay_ms=automatic,
                integrity_failures=sum(not r['integrity'] or r['visible_ms'] is None for r in rows))

def classification(rows):
    """One language pair, one frozen split. Count abstentions as missed classifications."""
    classes=('ordinary','comic','dramatic')
    if len({r['id'] for r in rows})!=len(rows):raise ValueError('duplicate item')
    counts=collections.Counter()
    bins=[[] for _ in range(10)]
    boundary=[]
    brier=[]
    for r in rows:
        y,p=r['label'],r['prediction']
        if y not in classes or p not in (*classes,None):raise ValueError('invalid class')
        counts[y,p]+=1
        if y!='ordinary':
            boundary.append(p in ('comic','dramatic') and r['predicted_word'] is not None and abs(r['word']-r['predicted_word'])<=1)
        probs=r.get('probabilities')
        if probs is None:continue
        if set(probs)!=set(classes) or any(not 0<=v<=1 for v in probs.values()) or abs(sum(probs.values())-1)>1e-6:
            raise ValueError('invalid probabilities')
        conf=max(probs.values())
        guess=max(classes,key=probs.get)
        bins[min(9,int(10*conf))].append(conf-int(y==guess))
        brier.append(sum((probs[c]-int(c==y))**2 for c in classes))
    result={}
    for c in classes:
        tp=counts[c,c]
        actual=sum(v for (y,p),v in counts.items() if y==c)
        pred=sum(v for (y,p),v in counts.items() if p==c)
        result[c]=dict(n=actual,precision=divide(tp,pred),recall=divide(tp,actual),f1=divide(2*tp,actual+pred))
    macro=statistics.mean(v['f1'] for v in result.values()) if all(v['n'] for v in result.values()) else None
    return dict(classes=result,macro_f1=macro,boundary_within_one=divide(sum(boundary),len(boundary)),
                calibration_n=len(brier),brier=divide(sum(brier),len(brier)),
                ece=divide(sum(abs(sum(b)) for b in bins),len(brier)),
                abstained=sum(v for (y,p),v in counts.items() if p is None))

def check_split(rows):
    seen={};collisions=collections.Counter();missing=collections.Counter()
    for row in rows:
        part=row['partition']
        if part not in ('train','validation','test'):raise ValueError('partition')
        for field in ('work','scene','series','performer','audio_hash','template','translation_group'):
            key=row.get(field)
            if not key:
                missing[field]+=1
                continue
            if seen.setdefault((field,key),part)!=part:collisions[field]+=1
    return dict(rows=len(rows),missing=dict(missing),cross_partition=dict(collisions),ready=bool(rows and not collisions and not missing and len({r['partition'] for r in rows})==3))
def interval(rows,rounds=5000):
    # Product of participant and scene multiplicities, preserving observed assignments.
    rng=random.Random(5091)
    participants=sorted({r['participant'] for r in rows})
    scenes=sorted({r['scene'] for r in rows})
    if len(rows)!=len({(r['participant'],r['scene']) for r in rows}):raise ValueError('repeated exposure')
    if len(participants)<2 or len(scenes)<2:return None
    draws=[]
    for _ in range(rounds):
        people=collections.Counter(rng.choices(participants,k=len(participants)))
        clips=collections.Counter(rng.choices(scenes,k=len(scenes)))
        den=[0,0];num=[0.,0.]
        for r in rows:
            arm=['original','edited'].index(r['mode'])
            w=people[r['participant']]*clips[r['scene']]
            den[arm]+=w;num[arm]+=w*float(r['comprehension'])
        if all(den):draws.append(num[1]/den[1]-num[0]/den[0])
    return dict(lower=percentile(draws,.025),upper=percentile(draws,.975),valid=len(draws),promotion=False)
def main():
    if sys.argv[1]=='design':
        writer=csv.writer(sys.stdout,lineterminator='\n')
        writer.writerow(['participant','order','scene','mode'])
        writer.writerows(schedule(int(sys.argv[2]),sys.argv[3:]))
    else:
        rows=list(map(json.loads,Path(sys.argv[2]).read_text('utf8').splitlines()))
        if sys.argv[1]=='classification':
            groups=collections.defaultdict(list)
            for r in rows:groups[(r['spoken'],r['written'],r['condition'])].append(r)
            print(json.dumps([dict(spoken=s,written=w,condition=c,metrics=classification(g)) for (s,w,c),g in groups.items()],indent=2))
        elif sys.argv[1]=='split':
            print(json.dumps(check_split(rows),indent=2))
        elif sys.argv[1]=='interval':
            print(json.dumps({g:interval([r for r in rows if g=='all' or r['caption_dependent']]) for g in ['all','caption_dependent']}))
        elif sys.argv[1]=='score':
            groups=collections.defaultdict(list)
            for r in rows:groups[r['method']].append(r)
            required={'source','global','pause','punctuation','line','context','human'}
            if not required.issubset(groups):raise ValueError('missing comparator')
            if any(len(group)!=len({r['id'] for r in group}) for group in groups.values()):raise ValueError('duplicate item')
            ids=lambda g:sorted((r['id'],r['reveal'],r['eligible'],r['onset_ms']) for r in g)
            if any(ids(g)!=ids(groups['source']) for g in groups.values()):raise ValueError('different test items')
            print(json.dumps({m:metrics(g) for m,g in groups.items()},indent=2))
        else:raise ValueError('unknown operation')
if __name__=='__main__':main()
