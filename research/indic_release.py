"""Paired short-file benchmark and an additional fixed range from OpenSLR66, no reference input to inference."""
from slr66 import *
import indic,tinyasr,os
from multilingual import choose,decode
def extra(last=False):
    hashes=[('female','9c1846c96939b147ef7134b95abdcdcdc37b0a5956ea0c25c052df1c61cc2c3f'),('male','5f8094f5436b18d34961896695d0212982f415220a15fc72b1e87563c9ea4325')]
    if last:hashes=[('female','272a45fe4ba5092a6cb995fb0215312b520ef1a9de67818b71c8a08b00b1bafc'),('male','66793f1eda7b8605bcc73f4d1356a8b0b4cdc76c92a34fc55af25f7a8da95120')]
    for tag,digest in hashes:
        src=root/(tag+('.final' if last else '.extra'))
        if not src.exists():
            from urllib.request import Request,urlopen
            url='https://www.openslr.org/resources/66/te_in_'+tag+'.zip'
            req=Request(url,headers={'Range':'bytes=400000000-404194303' if last else 'bytes=240000000-244194303','User-Agent':'NoSpoil/0.6.0'})
            with urlopen(req,timeout=60) as f:b=f.read(4194305)
            assert hashlib.sha256(b).hexdigest()==digest
            src.write_bytes(b)
        b=src.read_bytes()
        assert hashlib.sha256(b).hexdigest()==digest
        refs=dict(r.split('\t',1) for r in read(tag+'.tsv').decode().splitlines() if '\t' in r)
        offset=b.index(b'PK\x03\x04')
        while offset+30<=len(b):
            sig,_,flags,method,_,_,crc,size,n,l,e=struct.unpack_from('<4s5H3I2H',b,offset)
            assert sig==b'PK\x03\x04' and flags==0 and method==8 and n<4*1024**2
            name=b[offset+30:offset+30+l].decode()
            offset+=30+l+e
            if offset+size>len(b):break
            data=zlib.decompress(b[offset:offset+size],-15)
            offset+=size
            assert len(data)==n and zlib.crc32(data)==crc
            assert re.fullmatch('te[fm]_[0-9]+_[0-9]+[.]wav',name)
            path=root/name
            if not path.exists():path.write_bytes(data)
            assert path.read_bytes()==data
            yield path,refs[path.stem].removesuffix('\\n')
def sentence(ws):return ''.join((' ' if i and not w.join else '')+w.text for i,w in enumerate(ws))
if __name__=='__main__':
    model=indic.load(lab/'indic06')
    te=tinyasr.Model(pack(lab,'te'),vad=pack(lab,'vad'),offline=True,threads=1)
    result={}
    a,b=list(clips()),list(extra())
    speaker=lambda group:{f.stem.split('_')[1] for f,_ in group}
    print('speakers',speaker(a),speaker(b),flush=True)
    assert not speaker(a)&speaker(b)
    c=list(extra(True))
    print('third sample',speaker(c),len(c),flush=True)
    assert not {f for f,r in c}&{f for f,r in a+b}
    for group,inputs in [('third',c),('original',a),('additional',b)]:
        rows=[]
        for file,ref in inputs:
            begin=time.perf_counter()
            x=decode(file)
            try:
                base,_=choose(file,te,'te')
            except ValueError as e:
                if str(e)!='language_unconfirmed':raise
                base=[]
            updated,count=indic.refine(model,x,base)
            assert all(0<=w.start<w.end<=len(x)/16000+.00001 for w in updated)
            assert all(a.end<=b.start for a,b in zip(updated,updated[1:]))
            record=dict(file=file.stem,changed=count,before=errors(ref,sentence(base)),after=errors(ref,sentence(updated)),elapsed=time.perf_counter()-begin,seconds=len(x)/16000)
            rows.append(record)
            if len(rows)%20==0:print(group,len(rows),flush=True)
        totals={v:summary([{**row[v],'elapsed':row['elapsed'],'seconds':row['seconds']} for row in rows]) for v in ['before','after']}
        print(group,totals,flush=True)
        result[group]=dict(rows=rows,summary=totals)
        Path('evidence/indic-final.json').write_text(json.dumps(result,indent=1))
