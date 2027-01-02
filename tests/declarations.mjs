// Authored dialogue controls. No listener accuracy or automatic timing claims.
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
import {execFileSync} from "node:child_process";
const baseline=process.argv.includes("--baseline");
const code=baseline?execFileSync("git",["show","7b2d16e:web/languages.js"],{encoding:"utf8"}):fs.readFileSync("web/languages.js","utf8");
const api=vm.runInNewContext(code+"\ndialogueReview",{Intl});
const risks=[
 ["en","The killer is Mira.","Mira."],
 ["en","Your real mother is my sister.","my sister."],
 ["en","The real culprit was Drishti Rao.","Drishti Rao."],
 ["en","The traitor was the doctor.","the doctor."],
 ["te","అసలు హంతకుడు మా అన్నయ్య.","మా అన్నయ్య."],
 ["te","ద్రోహి నా తమ్ముడు.","నా తమ్ముడు."],
 ["mixed","The killer is నా అక్క.","నా అక్క."],
 ["mixed","అసలు దొంగ my brother.","my brother."],
 ["mixed","The murderer was maa annayya.","maa annayya."],
 ["mixed","Hanthakudu maa akka.","maa akka."],
 ["es","El asesino era Felipe.","Felipe."],
 ["it","L’assassino era Elena.","Elena."],
 ["de","Der Täter war Lukas.","Lukas."],
 ["pt","A culpada é Alice.","Alice."],
 ["fr","La tueuse était Amélie.","Amélie."],
 ["en","The mastermind is my grandmother.","my grandmother."],
 ["en","The murderer was Marie-Claire.","Marie-Claire."],
 ["te","అసలు హంతకుడు మా అన్నయ్యే.","మా అన్నయ్యే."],
 ["mixed","The murderer is నా తమ్ముడే.","నా తమ్ముడే."],
 ["en","The mole was our lawyer.","our lawyer."],
];
const safe=[
 ["The killer is not Mira."],["The real killer is unknown."],["The killer was never found."],
 ["The killer is Possibly Alex."],["The killer was Yesterday."],["The killer is Dead."],
 ["The killer was Never There."],["The killer is On The Run."],["The killer is No One."],
 ["The killer is Still Missing."],["The killer was Caught."],["The killer is A Mystery."],
 ["The killer is Christmas."],["The killer is In Custody."],["The killer is Alive."],
 ["The killer is Back."],["The killer is my car."],["The murderer is a nurse."],
 ["The killer is Mira?"],["- The murderer is Mira."],["The murderer is Mira or Sara."],
 ["హంతకుడు మా అన్నయ్య కాదు."],["దొంగ నా తమ్ముడు కాదేమో."],["The culprit was maa bike."],
 ["అసలు హంతకుడు మా నాన్న అయి ఉండవచ్చు."],["దొంగ నా సైకిల్."],
 ["Our brother arrived.","దొంగ నా తమ్ముడు."],["Mira walked away.","The killer is Mira."],
 ["మా అక్క వచ్చింది.","The killer is my sister."],["I saw my brother.","దొంగ మా అన్నయ్యే."],
 ["The killer was Noor.","The killer was Noor."],["El asesino es Nadie."],
 ["The murderer was Priya.","The killer was Priya Rao."],["Le tueur est Mort."],
 ["The murderer was Maya.","The murderer was Maya!"],["The killer is Batman?"],["The killer is Asha's brother."],
 ["The killer was Mira.\nRun!"],["[The killer is Mira.]"],["The killer is <i>Mira</i>."],
 ["The killer is The Police."],["The killer was Innocent."],["The killer is Somebody Else."],
 ["The murderer is Nina, I think."],["The killer is Now Here."],["The killer was Under Arrest."],
 ["The killer was Free."],["The murderer was Last Seen."],["The killer is You."],
 ["The killer is Not Known."],["The murderer is the best nurse."],["My mother was home.","The traitor is maa amma."]
];
const cues=lines=>lines.map((text,i)=>({text,id:i+1,start:i*3000000,end:i*3000000+2000000}));
function last(track,lang="mixed"){
 const copy=JSON.stringify(track);
 const result=api.detect(track,"",lang).find(f=>f.cue===track.length);
 assert.equal(copy,JSON.stringify(track));
 if(result)assert.ok(result.review_only&&!('time' in result)&&!('text' in result));
 return result
}
let missed=[],falseAlerts=[];
risks.forEach(([lang,line,answer],i)=>{
 const f=last(cues(["A silent night.",line]),lang);
 if(!f)return missed.push(i);
 assert.equal(api.excerpt(line,f)?.[1],answer);
 const t=cues([line]);
 assert.equal(last([{...t[0],protected:"speaker"}],lang),undefined);
 assert.equal(last([t[0],{...t[0],id:2}]),undefined)
});
safe.forEach((s,i)=>{if(last(cues(s)))falseAlerts.push(i)});
console.log(JSON.stringify({baseline,positive:risks.length,ordinary:safe.length,missed,falseAlerts}));
if(!baseline)assert.equal(missed.length+falseAlerts.length,0);
