// Additional authored controls. No human accuracy or timing claims.
import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
const baseline=process.argv.includes('--baseline');
const source=baseline?execFileSync('git',['show','v0.7.0:web/languages.js'],{encoding:'utf8'}):fs.readFileSync('web/languages.js','utf8');
const api=vm.runInNewContext(source+'\ndialogueReview',{document:{getElementById:()=>null},Intl});
const yes=[
 ['en','Who took the money?', 'The thief was my uncle.'],
 ['en','Who betrayed us?', 'Our lawyer.'],
 ['en','Who murdered him?', 'It was the nurse.'],
 ['en','Who stole the files?', 'The culprit was Noor.'],
 ['en','Who won the race?', 'The winner was Maya.'],
 ['en','Who was behind it?', 'It was Dr. Rao.'],
 ['en','Who was behind it? It was Dr. Patel.'],
 ['en','Who is my real father?', 'Your father is the driver.'],
 ['en','Who was the killer?', 'The killer was her sister.'],
 ['en','Which of them won?', 'The winner was Asha.'],
 ['en','Who did it?', 'It was my stepmother.'],
 ['te','అసలు హంతకుడు ఎవరు?', 'హంతకుడు మా అన్నయ్య.'],
 ['te','దొంగ ఎవరు?', 'దొంగ నా తమ్ముడు.'],
 ['te','ఎవరు గెలిచారు?', 'విజేత నా అక్క.'],
 ['te','ఎవరు చేశారు?', 'మా చెల్లెలే.'],
 ['te','అసలు నిందితుడు ఎవరు?', 'నిందితుడు మన బాబాయి.'],
 ['te','చంపిందెవరు?', 'మా నాన్న.'],
 ['mixed','Who did it?', 'Maa annayya.'],
 ['mixed','Who won?', 'విజేత మా అక్క.'],
 ['mixed','దొంగ ఎవరు?', 'The thief was my brother.'],
 ['mixed','Evaru gelicharu?', 'The winner was Priya.'],
 ['mixed','Who did it?', 'It was నా తమ్ముడు.'],
 ['mixed','ఎవరు?', 'It was my sister.'],
 ['mixed','Who was behind it?', 'It was my akka.'],
 ['en','Who saw it?', 'The witness was our cousin.'],
 ['en','Who was calling?', 'The caller was my father.'],
 ['en','Which team member betrayed us?', 'It was our coach.'],
 ['en','Who sent the note?', 'The sender was her mother.'],
];
const no=[
 ['en','Who did it?', 'It was London.'],
 ['en','Who did it?', 'It was Tuesday.'],
 ['en','Who did it?', 'It was Midnight.'],
 ['en','Who won?', 'The winner was announced.'],
 ['en','Who did it?', 'It was a Surprise.'],
 ['en','Who was here?', 'My sister called.'],
 ['en','Who is it?', 'It was Dr. Rao yesterday.'],
 ['en','Who is it?', 'It was Dr. Rao or Maya.'],
 ['en','Who did it?', 'It was my brother, apparently.'],
 ['en','Who did it?', 'It was my former teacher. Maybe.'],
 ['en','Who was it?', 'It was Your Honor.'],
 ['en','Who did it?', 'It was my birthday.'],
 ['en','My father is missing.','Who was calling?', 'The caller was my father.'],
 ['en','Who is it?', 'It was Professor.'],
 ['en','Who won?', 'The winner was Team Blue.'],
 ['en','Who got it?', 'It was New Delhi.'],
 ['en','Whose bag was it?', 'It was my sister’s.'],
 ['en','Who came?', 'It was my sister and brother.'],
 ['te','ఎవరు చేశారు?', 'నా సోదరి కాదు.'],
 ['te','ఎవరు వచ్చారు?', 'మా అమ్మ భోజనం.'],
 ['te','ఎవరు వచ్చారు?', 'మా నాన్న కారు.'],
 ['te','దొంగ ఎవరు?', 'దొంగ మా అన్నయ్య కాదేమో.'],
 ['te','ఎవరు?', 'మా అన్నయ్య ఫోన్.'],
 ['te','ఎవరు గెలిచారు?', 'విజేత ఇంకా తెలియదు.'],
 ['te','ఎవరు చేశారు?', 'మా చెల్లి పుస్తకం.'],
 ['te','ఎవరు వచ్చారు?', 'మా నాన్న ఇల్లు.'],
 ['mixed','అక్క నిన్న వచ్చింది.','Who did it?', 'It was my sister.'],
 ['mixed','My brother was there.','దొంగ ఎవరు?', 'దొంగ మా తమ్ముడు.'],
 ['mixed','Who won?', 'Maa akka kaademo.'],
 ['mixed','Who was it?', 'It was my akka anukunta.'],
 ['mixed','Who was it?', 'It was my akka కాదు.'],
 ['mixed','Who did it?', 'Naa car.'],
 ['en','Who was it?', 'It was May.'],
 ['en','Who was it?', 'It was Yesterday.'],
 ['en','Who won?', 'The winner was the best driver.'],
 ['en','Who was first?', 'It was the Red Team.']
];
let missed=[],falseAlerts=[];
for(const [expected,cases] of [[true,yes],[false,no]]){
 cases.forEach(([lang,...lines],index)=>{
  const cues=lines.map((text,i)=>({id:i+1,text,start:i*2000000,end:i*2000000+1500000}));
  const saved=JSON.stringify(cues);
  const flags=api.detect(cues,'',lang);
  if(flags.some(f=>f.cue===lines.length)!==expected)(expected?missed:falseAlerts).push(index);
  assert.equal(saved,JSON.stringify(cues));
  assert.ok(flags.every(f=>f.review_only&&!('time' in f)));
 });
}
console.log(JSON.stringify({positive:yes.length,ordinary:no.length,missed,falseAlerts}));
if(!baseline)assert.equal(missed.length+falseAlerts.length,0);
