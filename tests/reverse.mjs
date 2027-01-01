// Original development cases. No automatic edit or independent accuracy claim.
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
const api=vm.runInNewContext(fs.readFileSync(process.argv[2]||"web/languages.js","utf8")+"\ndialogueReview",{Intl});
const examples=[
 ["en","My brother is the killer.","the killer."],
 ["en","Our mother was the real mastermind!","the real mastermind!"],
 ["te","మా అన్నయ్యే హంతకుడు.","హంతకుడు."],
 ["te","నా అక్కే అసలు దొంగ.","అసలు దొంగ."],
 ["te","మా నాన్నే ద్రోహి.","ద్రోహి."],
 ["mixed","మా తమ్ముడే the killer.","the killer."],
 ["mixed","నా అక్క is the murderer.","the murderer."],
 ["mixed","Maa annayye killer.","killer."],
 ["mixed","My sister అసలు ద్రోహి.","అసలు ద్రోహి."],
 ["hi","मेरा भाई ही कातिल है।","कातिल है।"],
 ["ta","என் அண்ணன் தான் கொலையாளி.","கொலையாளி."],
 ["kn","ನನ್ನ ತಮ್ಮ ಕಳ್ಳ.","ಕಳ್ಳ."],
 ["ml","എന്റെ അച്ഛൻ കൊലയാളി.","കൊലയാളി."],
 ["bn","আমার বাবা খুনি।","খুনি।"],
 ["fr","Ma sœur est la tueuse.","la tueuse."],
 ["de","Mein Bruder war der Täter.","der Täter."],
 ["es","Mi hermana era la asesina.","la asesina."],
 ["pt","Meu irmão é o assassino.","o assassino."],
 ["it","Mia sorella è la colpevole.","la colpevole."],
 ["ru","Мой брат — убийца.","убийца."],
 ["ar","أخي هو القاتل.","القاتل."],
 ["zh","我的哥哥就是凶手。","凶手。"],
 ["ja","私の父が犯人です。","犯人です。"],
 ["ko","내 형이 범인이야.","범인이야."],
];
const safe=[
 "The killer is Very Quiet.","The killer is Extremely Dangerous.","The culprit was Already Known.",
 "The killer is Still Alive.","The killer was Long Gone.","The murderer is At Large.",
 "El asesino es Muy Peligroso.","Le tueur est Très Dangereux.","Der Täter ist Sehr Gefährlich.",
 "O assassino é Muito Perigoso.","Il colpevole è Molto Pericoloso.",
 "My sister isn't the killer.","He said my brother is the killer.","Your mother is the killer's sister.",
 "మా అన్నయ్య హంతకుడు కాదు.","నా అక్క దొంగ కావచ్చు.","Maa akka killer kaadu.",
 "నా అక్క ఫోన్ దొంగ.","నా అక్క the killer?","నా కారు దొంగ.","My brother works for the killer.",
 "मेरी बहन कातिल नहीं है।","Mi hermano no es el asesino.","我哥哥不是凶手。","私の父は犯人ではない。"
];
const cue=(text,i=0)=>({text,id:i+1,start:i*3000000,end:i*3000000+2100000});
let missed=[],falseAlerts=[],ordinary=0;
function check(cues,lang){
 const copy=JSON.stringify(cues);
 const last=api.detect(cues,"",lang).find(f=>f.cue===cues.length);
 assert.equal(JSON.stringify(cues),copy);
 return last
}
function decline(lines,lang="mixed"){if(check(lines,lang))falseAlerts.push(ordinary);ordinary++}
for(const [i,[lang,text,answer]] of examples.entries()){
 const f=check([cue(text)],lang);
 if(!f)missed.push(i);
 else{
  assert.ok(f.review_only&&!('text' in f)&&!('time' in f));
  assert.equal(api.excerpt(text,f)?.[1],answer)
 }
 decline([cue(text),cue(text,1)],lang);
 decline([cue(text.slice(0,-1)+"?")],lang);
 decline([{...cue(text),protected:"speaker"}],lang);
 decline([cue(text),{...cue("After.",1),start:1100000}],lang);
 decline([cue("- "+text)],lang)
}
for(const s of safe)decline([cue(s)]);
decline([cue("నా అన్నయ్య వచ్చాడు."),cue("My brother is the killer.",1)]);
decline([cue("My sister left."),cue("నేను వచ్చాను.",1),cue("మా అక్కే ద్రోహి.",2)]);
console.log(JSON.stringify({positive:examples.length,ordinary,missed,falseAlerts}));
if(!process.argv[2])assert.equal(missed.length+falseAlerts.length,0);
