"""Generate synthetic annotation queue v1 or score two independent JSONL files."""
from pathlib import Path
import json,sys,statistics,collections,random
root=Path(__file__).parent
def write(name,items):
    (root/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in items),encoding='utf8')
def generate():
    roles=['gardener','electrician','owner','baker','manager','usher','visitor','guide','painter','guard']
    places=['museum','office','lighthouse','hotel','cafe','school']
    items=['key','ticket','letter','clock','map','badge','stamp','parcel','receipt','photograph']
    splits=['train']*7+['validation']*1+['test']*2
    scenes=[];queue=[];guide=[]
    order=list(range(60));random.Random(73).shuffle(order)
    for j,k in enumerate(order):
        role=roles[k%10];place=places[k//10];obj=items[(k*7+k//10)%10]
        scene=f'ns-{k:02}'
        partition='train' if j<42 else ('validation' if j<51 else 'test')
        scenes.append(dict(scene=scene,partition=partition,edition='v1',source='generated text only',language='en',processing=True,publication=False,consent='no human subject',withdrawal='remove scene and regenerate downstream splits'))
        ordinary=[f'The {place} was nearly empty.',f'I put the {obj} on the table.',f'When did the {role} leave?',f'The {role} mentioned a delay.',f'We waited outside the {place}.']
        dramatic=[f'The last person inside was the {role}.',f'The missing {obj} was in my pocket.',f'The {place} had a second entrance.']
        comedy=[f'The {role} got promoted to customer.',f'I asked for a sign. They gave me a {obj}.',f'The {place} has a new security system. A very loud duck.']
        n=2+k%2
        for i,(kind,line) in enumerate(zip(['ordinary']*5+['dramatic']*n+['comic']*(5-n),ordinary+dramatic[:n]+comedy[:5-n])):
            key=f'{scene}-{i}'
            queue.append(dict(id=key,scene=scene,text=line,**{x:None for x in 'label reason span break_range onset_ms speaker prior feasible access'.split()}))
            guide.append(dict(id=key,intent=kind))
    write('scenes.jsonl',scenes);write('queue.jsonl',queue);write('intent.jsonl',guide)
    print(collections.Counter(x['partition'] for x in scenes),collections.Counter(x['intent'] for x in guide))
def score(paths):
    a,b=[{r['id']:r for r in map(json.loads,Path(p).read_text('utf8').splitlines())} for p in paths]
    if set(a)!=set(b) or len(a)<30:raise ValueError('Need 30+ paired IDs')
    n=len(a);classes=['ordinary','comic','dramatic','ambiguous']
    for d in (a,b):
        if any(v['label'] not in classes for v in d.values()):raise ValueError('missing label')
    count=lambda d,k:sum(x['label']==k for x in d.values())
    chance=sum(count(a,k)*count(b,k) for k in classes)/n**2
    disputes=[i for i in a if a[i]['label']!=b[i]['label']]
    diffs=[abs(statistics.mean(a[i]['onset_ms'])-statistics.mean(b[i]['onset_ms'])) for i in a if a[i]['onset_ms'] and b[i]['onset_ms']]
    print(json.dumps(dict(n=n,kappa=(1-len(disputes)/n-chance)/(1-chance) if chance<1 else None,median_ms=statistics.median(diffs) if diffs else None,paired_onsets=len(diffs),adjudicate=disputes)))
if __name__=='__main__':
    if len(sys.argv)>1:score(sys.argv[1:])
    else:generate()
