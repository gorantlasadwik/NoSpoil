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
def load_labels(path):
    result={}
    for r in map(json.loads,Path(path).read_text('utf8').splitlines()):
        if r['id'] in result:raise ValueError('duplicate annotation')
        onset=r.get('onset_ms')
        if onset is not None and (not isinstance(onset,list) or len(onset)!=2 or
            any(type(x)!=int or x<0 for x in onset) or onset[0]>onset[1]):
            raise ValueError('invalid onset range')
        span=r.get('span')
        if span is not None:
            raw=r['text'].encode()
            if len(span)!=2 or not 0<=span[0]<span[1]<=len(raw):raise ValueError('invalid span')
            raw[span[0]:span[1]].decode('utf8')
        result[r['id']]=r
    return result
def agreement(paths):
    if len(paths)!=2 or Path(paths[0]).samefile(paths[1]):raise ValueError('need two separate reviewer files')
    a,b=map(load_labels,paths)
    if set(a)!=set(b) or len(a)<30:raise ValueError('Need 30+ paired IDs')
    n=len(a);classes=['ordinary','comic','dramatic','ambiguous']
    for d in (a,b):
        if any(v['label'] not in classes for v in d.values()):raise ValueError('missing label')
    if any(any(a[i].get(k)!=b[i].get(k) for k in ('text','scene','edition')) for i in a):
        raise ValueError('mismatched source')
    count=lambda d,k:sum(x['label']==k for x in d.values())
    chance=sum(count(a,k)*count(b,k) for k in classes)/n**2
    disputes=[i for i in a if a[i]['label']!=b[i]['label']]
    diffs=[abs(statistics.mean(a[i]['onset_ms'])-statistics.mean(b[i]['onset_ms'])) for i in a if a[i]['onset_ms'] and b[i]['onset_ms']]
    review=[i for i in a if any(a[i].get(k)!=b[i].get(k) for k in ('label','span','break_range','feasible','prior','access')) or a[i]['label']=='ambiguous' or bool(a[i]['onset_ms'])!=bool(b[i]['onset_ms']) or (a[i]['onset_ms'] and b[i]['onset_ms'] and abs(statistics.mean(a[i]['onset_ms'])-statistics.mean(b[i]['onset_ms']))>150)]
    return dict(n=n,kappa=(1-len(disputes)/n-chance)/(1-chance) if chance<1 else None,median_ms=statistics.median(diffs) if diffs else None,paired_onsets=len(diffs),adjudicate=review,independence_verified=False,automatic=False)
def score(paths):
    print(json.dumps(agreement(paths)))
if __name__=='__main__':
    if len(sys.argv)>1:score(sys.argv[1:])
    else:generate()
