"""Scripted contrast cases for scope and abstention, distinct from audio regression data."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json,subprocess,sys
sys.path.insert(0,'tools')
from detect import detect
# Each tuple is an earlier disclosure, question, response, intended setup length.
pairs=[
("The courier did it.","Who set the trap?","It was the courier.",2),
("Nora signed it herself.","Who signed the page?","The signer was Nora.",3),
("The local librarian had the key.","Who had the key?","It was our librarian.",2),
("We visited the west wing.","Where did you see it?","I saw it in the west wing.",3),
("Uncle Dev found the notebook.","What did he find?","He found the notebook.",2),
("Everyone saw the gardener.","Who was hiding?","It was the gardener.",2),
("She bought glass slippers.","What did she buy?","She bought glass slippers.",2),
("The answer is a shadow.","What is the answer to the riddle?","It is a shadow.",2),
("That was my brother.","Who was outside?","It was her brother.",2),
("An owl took the keys.","Who took the keys?","The thief was an owl.",3),
("We all knew it was the judge.","Who left early?","The visitor was the judge.",3),
("The artist painted the ocean.","What did they paint?","They painted the ocean.",2),
]
controls=[
("Are you coming?","It was a long day."),
("Who is missing?","It is raining."),
("Who opened the window?","It is very cold."),
("Where is the key?","The box is red."),
("Who called?","It was a bad connection."),
("Who is here?","It was nearly midnight."),
("Where is the plane?","The pilot is tired."),
("Who brought dinner?","It was a mistake."),
("When did it arrive?","It was Tuesday."),
("What did he find?","The door is closed."),
("Who lost it?","It was probably you."),
("Who changed the score?","It was not my job."),
("Who knows?","It was a surprise."),
("Who is missing?","It was Dr. Lin or the driver."),
("Who was it?","The only dentist was James."),
("Who was it?","- It was Sam."),
("Who was it?","[distant] It was Sam."),
("Who was it?","It was Sam?"),
("Who was it?","It was my aunt. Or so I thought."),
("Who was it?","I think it was the singer."),
("Who was it?","That is none of your business."),
("What did he buy?","He was travelling."),
("Who was it?","It was a very long time ago."),
("Who was it?","It was the same as before."),
]
def measure():
    cases=[]
    for i,(prior,q,a,w) in enumerate(pairs):
        for known in (False,True):
            cases.append((f'pair-{i}-{int(known)}',[prior if known else 'I have no idea.','Wait a moment.','Tell me again.',q,a],None if known else w))
    cases.extend((f'control-{i}',[q,a],None) for i,(q,a) in enumerate(controls))
    results={}
    with TemporaryDirectory() as d:
        path=Path(d)/'dialogue.srt'
        for window in (2,8):
            decisions=[]
            for key,lines,want in cases:
                text=''.join(f'{i+1}\n00:00:{5*i:02},000 --> 00:00:{5*i+5:02},000\n{s}\n\n' for i,s in enumerate(lines))
                path.write_bytes(text.encode())
                h=detect(path,None,window)[-1]['review']
                decisions.append(dict(id=key,expected=want,actual=h['word'],reason=h['reason']))
            errors=[r['id'] for r in decisions if r['actual']!=r['expected']]
            false=sum(r['actual']!=None and r['expected']==None for r in decisions)
            print(window,'prior cues:',len(decisions),'cases',false,'false alerts',errors)
            results[window]=dict(errors=errors,false_alerts=false,rows=decisions)
    return results
if __name__=='__main__':
    data=measure()
    Path('evidence/detection-context.json').write_text(json.dumps(data,indent=2))
    if data[8]['errors']:sys.exit(1)
