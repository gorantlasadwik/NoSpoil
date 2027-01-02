"""Offline check with locally held OpenSLR 66 audio. No recordings included."""
from pathlib import Path
import base64,hashlib,json,struct,subprocess,wave,re,unicodedata,sys
from clock_public import clean,setup,root,eid
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path("../../research/lab/slr66")
def send(value):
    raw=json.dumps(value).encode()
    proc.stdin.write(struct.pack("<I",len(raw))+raw)
    proc.stdin.flush()
    count=struct.unpack("<I",proc.stdout.read(4))[0]
    return json.loads(proc.stdout.read(count))
def distance(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a):
        nxt=[i+1]
        for j,y in enumerate(b):
            nxt.append(min(nxt[-1]+1,row[j+1]+1,row[j]+int(x!=y)))
        row=nxt
    return row[-1]

clean()
print("Installer",hashlib.sha256(setup.read_bytes()).hexdigest())
subprocess.run([str(setup),"--install"],check=True)
try:
 with subprocess.Popen([str(root/"clock/NoSpoilClock.exe"),"chrome-extension://"+eid+"/"],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
  try:
   assert send(dict(service="YouTube",browser="chrome",speech="te"))["ready"]
   assert send(base64.b64encode(bytes(122880)).decode())["text"]==""
   print("PASS silence produced no speech")
   seen=total=edits=chars=char_edits=exact=references=0
   for sex in ['female','male']:
    count=0
    for s in (base/(sex+'.tsv')).read_text('utf8').splitlines():
     name,ref=s.split('\t')[:2]
     f=base/(name+'.wav')
     if not f.exists():continue
     with wave.open(str(f)) as w:
      if w.getnframes()/w.getframerate()>3.84 or w.getframerate()!=48000:continue
      from array import array
      a=array('h',w.readframes(w.getnframes()))
      audio=array('h',(sum(a[i:i+3])//3 for i in range(0,len(a)-2,3))).tobytes()
     result=send(base64.b64encode(audio.ljust(122880,b'\0')).decode())["text"]
     words=lambda v:re.sub(r'[^\u0c00-\u0c7f ]','',unicodedata.normalize('NFC',v)).split()
     a,b=words(ref),words(result)
     edits+=distance(a,b)
     references+=len(a)
     chars+=len(''.join(a))
     char_edits+=distance(''.join(a),''.join(b))
     exact+=a==b
     total+=1
     print(name,'Telugu script',bool(words(result)),'exact',words(ref)==words(result),'common words',len(set(words(ref))&set(words(result))),flush=True)
     seen+=bool(words(result))
     count+=1
    print(sex,count)
   print("Telugu",seen,"of",total,"exact",exact,"word edits",edits,"of",references,"character edits excluding spaces",char_edits,"of",chars)
   assert total>=6 and seen==total
   if total==41 and references==170:
    assert edits<58 and char_edits<45 and exact>13
  finally:proc.stdin.close()
finally:
 subprocess.run([str(setup),"--remove"],check=True)
 clean()
