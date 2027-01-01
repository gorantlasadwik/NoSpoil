"""Synthetic Q/A hard negatives and independently specified positive word boundaries."""
from pathlib import Path
import tempfile,sys,json,subprocess
sys.path.insert(0,'tools')
from detect import detect
# Adversarial diagnostics, not a hidden test. Hard negatives have realistic grammatical answers.
cases=[
 ("Who drove the van?","It was the middle of winter.",None),
 ("Who sold the building?","The market is the problem.",None),
 ("Who wrote the clue?","It was the first time we met.",None),
 ("Who followed you?","There is the station.",None),
 ("Who made the call?","It was my birthday.",None),
 ("Who changed it?","It was the wrong number.",None),
 ("Who is in charge?","That is the question.",None),
 ("Who left this note?","The sky is the limit.",None),
 ("Who drew the picture?","It was my turn.",None),
 ("Who saw you?","It was the best day ever.",None),
 ("Who reached the cabin?","It was our last hope.",None),
 ("What is the code?","The weather is fine.",None),
 ("What is the secret?","I am tired.",None),
 ("What is it?","It is hard to say.",None),
 ("What is the address?","It is too soon to tell.",None),
 ("What did the runner win?","It was fun.",None),
 ("What is the answer?","It is unclear.",None),
 ("What did they choose?","It was a nice day.",None),
 ("Which desk did he use?","It was lovely.",None),
 ("Why did he leave?","It was late.",None),
 ("How was lunch?","It was good.",None),
 ("Who won?","It was the captain.",2),
 ("Who unlocked it?","The thief was her aunt.",3),
 ("Where was the book?","It was behind the radiator.",2),
 ("What did they bring?","They brought a parrot.",2),
 ("What is the missing number?","The number is seventeen.",3),
 ("Who sent you?","It was Doctor Green.",2),
 ("Who had the badge?","The stranger was the mayor.",3),
 ("Who stopped the clock?","It was my neighbour.",2),
 ("What did they order?","They ordered the spare engine.",2),
 ("Where did they stay?","We stayed by the river.",2),
 ("Who stole my watch?","It was the night guard.",2),
 ("What did the map show?","It was a tunnel.",2)]
def run(engine,items):
    rows=[]
    with tempfile.TemporaryDirectory() as temp:
        track=Path(temp)/'case.srt'
        for i,(q,a,w) in enumerate(items):
            track.write_bytes(f'1\n00:00:00,000 --> 00:00:03,000\n{q}\n\n2\n00:00:03,000 --> 00:00:10,000\n{a}\n'.encode())
            data=subprocess.check_output([engine,'detect',track,'8'])
            r=json.loads(data.splitlines()[1])['review']
            rows.append(dict(id=i,expected=w,word=r['word'],reason=r['reason']))
    return rows
def report(rows):
    return dict(n=len(rows),positives=sum(x['expected'] is not None for x in rows),
        correct_word=sum(x['word'] is not None and x['word']==x['expected'] for x in rows),
        false_alerts=sum(x['word'] is not None and x['expected'] is None for x in rows),
        errors=[x['id'] for x in rows if x['word']!=x['expected']])
if __name__=='__main__':
    exe=Path('target/release/nospoil.exe' if sys.platform=='win32' else 'target/release/nospoil')
    rows=run(exe,cases);r=report(rows);print(r)
    tag='baseline' if '--baseline' in sys.argv else 'revised'
    Path('evidence/precision-'+tag+'.json').write_text(json.dumps(dict(summary=r,rows=rows),indent=2))
    if tag=='revised':assert not r['errors']
