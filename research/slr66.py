"""Private evaluation on Google OpenSLR 66, CC BY-SA 4.0. No speech or text in output."""
import sys,json,hashlib,struct,zlib,re,time,unicodedata,wave
from pathlib import Path
sys.path.insert(0,'tools')
from draft import pack
lab=Path('research/lab')
root=lab/'slr66'
digests={
'female.prefix':'1993a4c9d15947139fb60cf8838a282221fe38e5c05e1c8db7f84e08d9ad03c1',
'female.tsv':'386f5cb4ee317f4db359ec093b491679e4a3d381aaa968b370acc54e89c95485',
'male.prefix':'61e7df3cd94e43360e550e6a1e8395b74f0ed0bba058c81f2e52c72fc5574f58',
'male.tsv':'028bccea8b69c273cb78aa489549e5f1751e39a5e71b071c75e90a49446a952a'}
def read(name):
    data=(root/name).read_bytes()
    if hashlib.sha256(data).hexdigest()!=digests[name]:raise RuntimeError('asset mismatch')
    return data
def clips():
    for group in ['female','male']:
        index=read(group+'.tsv')
        refs=dict(r.split('\t',1) for r in index.decode().splitlines() if '\t' in r)
        raw=read(group+'.prefix')
        offset=0
        while offset+30<=len(raw):
            magic,_,flags,method,_,_,crc,size,n,l,e=struct.unpack_from('<4s5H3I2H',raw,offset)
            assert magic==b'PK\x03\x04' and flags==0 and method==8 and n<4*1024**2
            name=raw[offset+30:offset+30+l].decode()
            offset+=30+l+e
            if offset+size>len(raw):break
            data=zlib.decompress(raw[offset:offset+size],-15)
            offset+=size
            assert len(data)==n and zlib.crc32(data)==crc
            if name=='line_index.tsv':
                assert data==index
                continue
            assert re.fullmatch('te[fm]_[0-9]+_[0-9]+[.]wav',name)
            path=root/name
            if not path.exists():path.write_bytes(data)
            assert path.read_bytes()==data
            yield path,refs[path.stem].removesuffix('\\n')
def norm(s):
    return ''.join(c.lower() for c in unicodedata.normalize('NFC',s) if c.isalnum() or c.isspace() or '\u0c00'<=c<='\u0c7f').split()
def distance(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        new=[i]
        for j,y in enumerate(b,1):new.append(min(new[-1]+1,row[j]+1,row[j-1]+(x!=y)))
        row=new
    return row[-1]
def errors(reference,hyp):
    a,b=norm(reference),norm(hyp)
    return dict(words=len(a),word_errors=distance(a,b),chars=len(''.join(a)),char_errors=distance(''.join(a),''.join(b)),empty=not b,exact=a==b)
def summary(rows):
    count=lambda k:sum(r[k] for r in rows)
    return dict(n=len(rows),wer=count('word_errors')/count('words'),cer=count('char_errors')/count('chars'),empty=count('empty'),exact=count('exact'),rtf=count('elapsed')/count('seconds'))
if __name__=='__main__':
    assert distance('abc','abc')==0 and distance('abc','ace')==2 and distance('','a')==1
    assert errors('తెలుగు', 'తెలుగు.')['exact']
    import tinyasr as tr
    model=tr.Model(pack(lab,'te'),vad=pack(lab,'vad'),offline=True,threads=1)
    rows=[]
    for f,ref in clips():
        with wave.open(str(f),'rb') as w:duration=w.getnframes()/w.getframerate()
        start=time.perf_counter()
        result=model.transcribe(f,language='te')
        rows.append(dict(id=f.stem,seconds=duration,elapsed=time.perf_counter()-start,**errors(ref,result.text)))
        if len(rows)%10==0:print(summary(rows),flush=True)
    print(summary(rows))
    Path('evidence/native-te.json').write_text(json.dumps(dict(summary=summary(rows),rows=rows),indent=2))
