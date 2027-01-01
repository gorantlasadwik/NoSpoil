// Original local regressions. Keep separate from human evaluation.
import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
const baseline=process.argv.includes('--baseline');
const src=baseline?execFileSync("git",["show","v0.6.0:web/languages.js"],{encoding:'utf8'}):fs.readFileSync("web/languages.js","utf8");
const api=vm.runInNewContext(src+'\ndialogueReview',{document:{getElementById:()=>null},Intl});
const cues=lines=>lines.map((text,i)=>({id:i+1,text,start:2000000*i,end:2000000*i+1500000}));
const reject=[
 ['te','అది ఎవరు?','నా అక్క కాదులే.'],
 ['te','ఎవరు?','మా నాన్న కాదు కదా.'],
 ['te','ఎవరు?','నా స్నేహితుడు అనుకుంటా.'],
 ['te','ఎవరు?','మా అమ్మ చెప్పింది.'],
 ['te','అక్కడ ఎవరు?','నా దగ్గర డబ్బు లేదు.'],
 ['te','Evaru?','Maa amma kaadhu.'],
 ['te','Evaru?','Naa akka anukunta.'],
 ['hi','वह कौन है?','मेरी बहन शायद।'],
 ['hi','कौन था?','मेरी बहन ने कहा।'],
 ['ta','அது யார்?','என் அக்கா இருக்கலாம்.'],
 ['en','Who was it?','It was probably Maria.'],
 ['en','Who was it?','It was September.'],
 ['en','Who was it?','My brother works with John.'],
 ['en','Who did it?','It was in London.'],
 ['en','Who called?','My sister lives in Paris.'],
 ['en','Who came?','My son or my daughter.'],
 ['en','Who came?','It was an ordinary Tuesday.'],
 ['en','Who came?','It was a rainy afternoon.'],
 ['en','Who called?','It was Alex. Then we left.'],
 ['es','¿Quién fue?','Fue una sorpresa.'],
 ['es','¿Quién era?','Era mi hermana o mi prima.'],
 ['fr','Qui était là ?','C’était peut-être Luc.'],
 ['fr','Qui a appelé ?','Ma sœur a dit non.'],
 ['de','Wer war es?','Es war gestern.'],
 ['de','Wer war es?','Es war mein Bruder oder Paul.'],
 ['ja','誰？','私の姉だと思う。'],
 ['zh','谁来了？','是我的朋友或者哥哥。'],
 ['zh','是谁？','是昨天。'],
 ['ar','من جاء؟','كان يومًا جميلًا.'],
 ['ru','Кто там?','Это была не она.'],
 ['pt','Quem foi?','Foi ontem.'],
 ['mixed','Who was it?','నా అక్క kaadhu.'],
 ['mixed','ఎవరు?','It was నా అక్క కాదు.'],
 ['mixed','Who came?','Maa sister or brother.'],
 ['te','నా అక్క వచ్చింది.',...Array(10).fill('అవును.'),'ఎవరు?','నా అక్క.'],
 ['en','My sister arrived.',...Array(12).fill('Okay.'),'Who did it?','It was my sister.'],
 ['te','నా అక్క. ఇంకేం?','నా అక్క.'],
 ['en','Who was the witness?', 'It was Dr. Brown. Maybe.']
];
const accept=[
 ['te','సాక్షి ఎవరు?','నా అక్క.'],
 ['te','ఎవరు వచ్చారు?','మా చెల్లెలు.'],
 ['te','ఎవరది?','అది మా నాన్న.'],
 ['te','ఎవరూ కాదు.','అసలు సాక్షి ఎవరు?','ఆ సాక్షి మా అన్న.'],
 ['te','ఆ వ్యక్తి ఎవరు?','అతను మా బాబాయి.'],
 ['te','ఆమె ఎవరు?','తను నా స్నేహితురాలు.'],
 ['te-Latn','Witness yevaru?','Adi maa akka.'],
 ['te-Latn','Evaradi?','Aame naa chelli.'],
 ['mixed','Who was it?','అది మా అమ్మ.'],
 ['mixed','ఎవరు?','It was my sister.'],
 ['mixed','Qui était là ?','It was my mother.'],
 ['mixed','¿Quién fue?','నా చెల్లి.'],
 ['mixed','Who came?','मेरी बहन।'],
 ['mixed','谁来了？','私の姉。'],
 ['mixed','వచ్చింది ఎవరు?','It was నా అక్క.'],
 ['en','Who called?','It was Anna.'],
 ['en','Who called? It was Anna.'],
 ['en','Who called?”','“My aunt.”'],
 ['es','¿Quién era?','Era mi hermana.'],
 ['fr','Qui était là ?','C’était Élodie.'],
 ['ar','مَنْ جَاءَ؟','كَانَتْ أُخْتِي.'],
 ['el','Ποιος ήταν;','Ήταν η Μαρία.'],
 ['zh','是谁？','是我姐姐。'],
 ['ja','誰？','私の姉。'],
 ['ko','누구야?','내 오빠.'],
 ['hi','वो कौन थी?','वो मेरी बहन थी।'],
 ['te','అది ఎవరు？','అది నా అక్క.']
];
const summary={baseline,positives:accept.length,ordinary:reject.length,misses:[],falseAlerts:[]};
for(const [cases,bad,wanted] of [[accept,summary.misses,1],[reject,summary.falseAlerts,0]]){
 cases.forEach(([lang,...lines],i)=>{
  const input=cues(lines),snapshot=JSON.stringify(input);
  const result=api.detect(input,'',lang);
  assert.equal(JSON.stringify(input),snapshot);
  assert(result.every(f=>f.review_only===true && !('time' in f)));
  if(result.length!==wanted||wanted===1&&result[0].cue!==lines.length)bad.push([i,lang]);
 });
}
console.log(JSON.stringify(summary));
if(!baseline){assert.deepEqual(summary.misses,[]);assert.deepEqual(summary.falseAlerts,[])}
