// Long-range dialogue continuity. Development scripts, never human labels.
import fs from "node:fs";
import vm from "node:vm";
import assert from "node:assert/strict";
const api=vm.runInNewContext(fs.readFileSync(process.argv[2]||"web/languages.js","utf8")+"\ndialogueReview",{Intl});
const groups=[
 ["The killer is my brother.","మా అన్నయ్యే హంతకుడు.","मेरा भाई ही कातिल है।","Mi hermano es el asesino.","Meu irmão é o assassino.","Mon frère est le tueur.","Mein Bruder ist der Mörder.","Mio fratello è l’assassino.","Мой брат — убийца.","أخي هو القاتل.","내 형이 범인이야.","我的哥哥就是凶手。","私の兄が犯人です。","என் அண்ணன் தான் கொலையாளி.","ನನ್ನ ಅಣ್ಣ ಕೊಲೆಗಾರ.","എന്റെ ചേട്ടൻ കൊലയാളി.","আমার ভাই খুনি।","Maa annayye killer."],
 ["The traitor was my sister.","నా అక్కే అసలు ద్రోహి.","Mi hermana era la traidora.","私の姉は裏切り者だった。"],
 ["The real thief is our father.","మా నాన్నే దొంగ.","আমার বাবা চোর।"],
 ["The murderer was Mira.","The killer is Mira!","El asesino fue Mira.","La tueuse est Mira."]
];
const pairs=[];
for(const rows of groups)for(const s of rows.slice(1))pairs.push([rows[0],s],[s,rows[0]]);
const novel=[
 ["My brother was the killer.","My brother was the traitor."],
 ["My sister was the traitor.","My sister is the thief."],
 ["My sister was the killer.","My brother was the killer."],
 ["My brother was the killer.","Her brother was the killer."],
 ["మా అన్నయ్యే హంతకుడు.","మా నాన్నే హంతకుడు."],
 ["The killer was Mira.","The killer was Meera."],
 ["The killer was Mira.","The thief is Mira."],
 ["My mother was the killer.","The killer is my father."],
 ["Who is the killer?","The killer is my sister."],
 ["The killer wasn't my mother.","My mother is the killer."],
 ["My sister was the traitor.","నా అక్కే హంతకురాలు."],
 ["The thief was my father.","My father was the traitor."]
];
let missed=[],falseAlerts=[],positive=0,ordinary=0;
for(const [before,after] of [...pairs,...novel]){
 const cues=[before,...Array.from({length:51},(_,i)=>"Scene "+i+"."),after].map((text,i)=>({id:i+1,text,start:i*3000000,end:i*3000000+2100000}));
 const initial=JSON.stringify(cues);
 const found=api.detect(cues,"","mixed");
 assert.equal(JSON.stringify(cues),initial);
 for(const f of found)assert.ok(f.review_only&&!('text' in f)&&!('time' in f));
 const result=found.find(f=>f.cue===cues.length);
 if(ordinary<pairs.length){
  if(!found.some(f=>f.cue===1))missed.push(positive);
  positive++;
  if(result)falseAlerts.push(ordinary);
  ordinary++
 }else{
  if(!result)missed.push(positive);
  positive++
 }
}
console.log(JSON.stringify({positive,ordinary,missed,falseAlerts}));
if(!process.argv[2])assert.equal(missed.length+falseAlerts.length,0);
