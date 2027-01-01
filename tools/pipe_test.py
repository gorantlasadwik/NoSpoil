"""Replay the private rapid fixture through the packaged Jobs stdin at 1x."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess as sp,sys,time,zipfile,json,hashlib
from multilingual import decode

def test(phrases=False):
    lab=Path("research/lab").resolve()
    data=(bytes(64000)+decode(lab/"rapid.wav").tobytes()).ljust(25*32000,b'\0')
    assert len(data)==800000
    archive=Path("build/NoSpoil-jobs-0.8.2.zip")
    with TemporaryDirectory() as folder:
        with zipfile.ZipFile(archive) as z:z.extractall(folder)
        cmd=[sys.executable,'streaming.py','--packs',lab,'--language','en','--delayed-preview']
        if phrases:cmd.insert(2,'--phrases')
        before=set(Path(folder).iterdir())
        with sp.Popen(cmd,cwd=folder,stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.PIPE) as child:
            assert b'16 kHz' in child.stderr.readline()
            from threading import Thread
            obs=[]
            def read():
                for line in child.stdout:
                    obs.append((time.monotonic()-start,json.loads(line)))
            start=time.monotonic()
            listener=Thread(target=read)
            listener.start()
            for i in range(250):
                time.sleep(max(0,start+(i+1)/10-time.monotonic()))
                child.stdin.write(data[i*3200:(i+1)*3200])
                child.stdin.flush()
            child.stdin.close()
            assert child.wait(timeout=10)==0
            listener.join(3)
        assert all(x['draft'] for _,x in obs)
        previews=[(t,r) for t,r in obs if r.get("action")=="replace_preview" and r['text']]
        commits=[(t,r) for t,r in obs if r.get("action")=="commit_and_clear_preview"]
        if phrases:
            assert not previews and commits
            assert all(0<=r['buffered_ms']<=3000 and r['forced_cuts']==0 for _,r in obs)
            assert all(r['first_word_delay_ms']>=r['delay_ms']>=0 for _,r in commits)
        else:
            assert previews and commits and previews[0][0]<commits[0][0]
        count=sum(r['text'].casefold().split().count('who') for _,r in commits)
        assert count==4,count
        assert not any(p for p in set(Path(folder).iterdir())-before if p.name!='__pycache__')
        assert sp.run(cmd[:-1],input=b'',capture_output=True,cwd=folder).returncode!=0
        assert sp.run(cmd,input=b'a',capture_output=True,cwd=folder).returncode!=0
        print(json.dumps(dict(package=hashlib.sha256(archive.read_bytes()).hexdigest(),blocks=250,
            phrases=phrases,first_preview_s=previews[0][0] if previews else None,first_commit_s=commits[0][0],previews=len(previews),commits=len(commits),
            target_words=count,peak_reported_delay_ms=max(r['delay_ms'] for t,r in commits),no_opt_in_refused=True,
            truncated_sample_refused=True)))
if __name__=='__main__':test('--phrases' in sys.argv)
