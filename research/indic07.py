"""Additional read-speech evaluation. All complete clips in six fixed OpenSLR 66 ranges.
Use the model files from the model card. First measurements in indic-07.json used the 0.6.0 merge. Use indic_validation07.py for the current merge.
"""
from slr66 import *
from indic_release import sentence
from multilingual import choose,decode
import tinyasr,indic
from urllib.request import Request,urlopen
ranges = {
    "female.80000000": "544019dee8f1a7956b293f24029e284dd848266f09af3566e53bf35644cd0ab9",
    "male.80000000": "60bf2209f26e819add4f09d87163e270f7fa20a2470bfd0fab6d134da8c157a2",
    "female.160000000": "0d32ed7bfcf92268ce49641a452e0e6cde5fd2c0d7737504025bd0d6117f959d",
    "male.160000000": "1e4d5c1ac22d4a42972961a805d267105418f8cbf68cd863e017b5284ae1a35d",
    "female.320000000": "29780c9c556ba821d12df7476f9b61faf6b8723948e5aa926fa754eac0b03ce9",
    "male.320000000": "1f8622bc09454d7b707c2af170409601c071afd526b9ed89da9293df508717d7"
}
def evaluate(ranges=ranges):
    root.mkdir(parents=True,exist_ok=True)
    for filename,digest in ranges.items():
        tag,begin=filename.split('.')
        src=root/filename
        if not src.exists():
            url='https://www.openslr.org/resources/66/te_in_'+tag+'.zip'
            req=Request(url,headers={'Range':f'bytes={begin}-{int(begin)+4194303}','User-Agent':'NoSpoil/0.7.0'})
            with urlopen(req,timeout=60) as f:
                assert f.status==206
                data=f.read(4194305)
            assert hashlib.sha256(data).hexdigest()==digest
            src.write_bytes(data)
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
            data=zlib.decompressobj(-15).decompress(b[offset:offset+size],n+1)
            offset+=size
            assert len(data)==n and zlib.crc32(data)==crc
            assert re.fullmatch('te[fm]_[0-9]+_[0-9]+[.]wav',name)
            path=root/name
            if not path.exists():path.write_bytes(data)
            assert path.read_bytes()==data
            yield path,refs[path.stem].removesuffix('\\n')

if __name__=='__main__':
    known=json.loads(Path('evidence/indic-final.json').read_text())
    previous={r['file'] for group in known.values() for r in group['rows']}
    speakers={s.split('_')[1] for s in previous}
    inputs=list(evaluate())
    assert len(inputs)==len({p.stem for p,_ in inputs})
    assert not {p.stem for p,_ in inputs}&previous
    new={p.stem.split('_')[1] for p,_ in inputs}
    print('clips',len(inputs),'speakers',len(new),'prior speakers',len(speakers&new),flush=True)
    model=indic.load(lab/'indic06')
    te=tinyasr.Model(pack(lab,'te'),vad=pack(lab,'vad'),offline=True,threads=1)
    result={'speakers':len(new),'prior_speakers':len(new&speakers),'independent_review':False}
    for group,inputs in [('new_ranges',inputs)]:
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
        Path('build/indic-development.json').write_text(json.dumps(result,indent=1))
