// Author-written stress cases only. Preserve review-only behavior.
import fs from "node:fs";
import vm from "node:vm";
import assert from "node:assert/strict";
const api=vm.runInNewContext(fs.readFileSync(process.argv[2]||"web/languages.js","utf8")+"\ndialogueReview",{Intl});
const samples=[
 ["en","Who is the real murderer?","It was me."],
 ["en","Who killed her?","I did."],
 ["te","అసలు హంతకుడు ఎవరు?","నేనే."],
 ["te","అతన్ని చంపింది ఎవరు?","నేనే చంపాను."],
 ["te","ఆమెను ఎవరు చంపారు?","నేను చంపాను."],
 ["mixed","Who was the traitor?","నేనే!"],
 ["mixed","అసలు ద్రోహి ఎవరు?","It was me."],
 ["mixed","Killer evaru?","Nene."],
 ["mixed","Hanthakudu yevaru?","Nené!"],
 ["mixed","కిల్లర్ ఎవరు?","Nene."],
 ["hi","असली कातिल कौन है?","मैं हूँ।"],
 ["ta","கொலையாளி யார்?","நான்தான்."],
 ["kn","ಕೊಲೆಗಾರ ಯಾರು?","ನಾನೇ."],
 ["ml","കൊലയാളി ആരാണ്?","ഞാനാണ്."],
 ["bn","খুনি কে?","আমি।"],
 ["es","¿Quién es el asesino?","Soy yo."],
 ["fr","Qui est le meurtrier ?","C’est moi."],
 ["pt","Quem é o assassino?","Sou eu."],
 ["it","Chi è il colpevole?","Sono io."],
 ["de","Wer ist der Mörder?","Ich bin es."],
 ["ru","Кто убийца?","Это я."],
 ["ar","من القاتل؟","أنا."],
 ["zh","凶手是谁？","是我。"],
 ["ja","犯人は誰？","私です。"],
 ["ko","범인은 누구야?","나야."],
];
const lines=ss=>ss.map((text,i)=>({text,start:i*2700000,end:i*2700000+1700000,id:i+1}));
let missed=[],falseAlerts=[],ordinary=0,positive=0;
function last(track,lang){
 const bytes=JSON.stringify(track);
 const result=api.detect(track,"",lang).find(f=>f.cue===track.length);
 assert.equal(bytes,JSON.stringify(track));
 return result
}
function check(track,lang,answer){
 const f=last(track,lang);
 if(!f||api.excerpt(track.at(-1).text,f)?.[1]!==answer)missed.push(positive);
 if(f)assert.ok(f.review_only&&!('time' in f)&&!('text' in f));
 positive++
}
function no(track,lang="mixed"){
 if(last(track,lang))falseAlerts.push(ordinary);
 ordinary++
}
const filler=Array.from({length:48},(_,i)=>"Scene "+i+".");
for(const [lang,q,a] of samples){
 check(lines([q,a]),lang,a);
 check(lines([q+" "+a]),lang,a);
 no(lines([a]),lang);
 no(lines(["Who is at the door?",a]),lang);
 no(lines([q,a.slice(0,-1)+"?"]),lang);
 no(lines([q,a,q,a]),lang);
 no(lines([q,a,...filler,q,a]),lang);
 no(lines([q,a,...filler,q+" "+a]),lang);
 no(lines(["- "+q,a]),lang);
 const pair=lines([q,a]);
 no([pair[0],{...pair[1],start:8500000,end:10200000}],lang);
 no([{...pair[0],end:3500000},pair[1]],lang);
 no([pair[0],{...pair[1],protected:"access_or_multiline"}],lang);
}
for(const text of ["The killer was Mira.","మా అన్నయ్యే హంతకుడు.","Mi hermana era la asesina.","私の父が犯人です。"]){
 no(lines([text,...filler,text]));
 no(lines(["- "+text,...filler,text]))
}
for(const pair of [
 ["Who killed him?","I didn't."],["Who killed her?","I did not."],["Who is the killer?","It might be me."],
 ["Who is the killer?","I did."],["Who was the thief?","నేనే చంపాను."],["Who called the killer?","I did."],
 ["Who was the murderer?","I was there."],["Who is the killer?","It was me, he said."],
 ["Who was the murderer?","I was kidding."],["Who is the killer?","Not me."],["Who was the murderer?","Soy yo."],
 ["Did they find the murderer?","Me."],["Who is the killer?","It was me… or my sister."],
 ["అసలు హంతకుడు ఎవరు?","నేను కాదు."],["Killer evaru?","Nenu kaadu."],["ఎవరు వచ్చారు?","నేనే."],
 ["కిల్లర్ ఎవరు?","నేనేమో."],["कातिल कौन है?","मैं नहीं।"],["凶手是谁？","不是我。"],
 ["犯人は誰？","私ではない。"],["Wer ist der Mörder?","Ich nicht."],["Qui est le tueur ?","Pas moi."],
 ["Who killed her?","I did. I guess."],["Who was the killer?","Me too."],["Who killed him?","Me?!"]
])no(lines(pair));
console.log(JSON.stringify({positive,ordinary,missed,falseAlerts}));
if(!process.argv[2])assert.equal(missed.length+falseAlerts.length,0);
