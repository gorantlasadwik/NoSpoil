// Direct reveals in native scripts, mixed subtitles, and paired controls.
// Never reuse these authored inputs as an independent evaluation split.
import fs from "node:fs";
import assert from "node:assert/strict";
import vm from "node:vm";
const baseline=!!process.argv[2];
const api=vm.runInNewContext(fs.readFileSync(process.argv[2]||"web/languages.js","utf8")+"\ndialogueReview",{Intl});
const examples=[
 // language, declaration, highlighted tail, earlier disclosure, ordinary continuation
 ["hi","कातिल मेरा भाई है।","मेरा भाई है।","అన్న వచ్చాడు.","कातिल मेरा भाई नहीं है।"],
 ["hi","असली हत्यारा मेरी बहन थी।","मेरी बहन थी।","My sister knows.","कातिल कोई और है।"],
 ["hi","चोर मेरे पिता हैं।","मेरे पिता हैं।","నాన్న వచ్చారు.","चोर मेरे घर में है।"],
 ["ta","கொலையாளி என் அண்ணன்.","என் அண்ணன்.","My brother is home.","கொலையாளி என் அண்ணன் இல்லை."],
 ["kn","ಕೊಲೆಗಾರ ನನ್ನ ತಂಗಿ.","ನನ್ನ ತಂಗಿ.","My sister is home.","ಕೊಲೆಗಾರ ನನ್ನ ತಂಗಿ ಅಲ್ಲ."],
 ["ml","കൊലയാളി എന്റെ അമ്മ.","എന്റെ അമ്മ.","My mother is home.","കൊലയാളി എന്റെ അമ്മ അല്ല."],
 ["bn","খুনি আমার বাবা।","আমার বাবা।","My dad knows.","খুনি আমার বাবা নয়।"],
 ["te","అసలు హంతకుడు మా నాన్నే.","మా నాన్నే.","पिता आए।","అసలు హంతకుడు మా నాన్న కాదు."],
 ["te","హంతకుడు మా అన్నయ్యే!","మా అన్నయ్యే!","என் அண்ணன் வந்தார்.","హంతకుడు మా కుటుంబంలో ఉన్నాడు."],
 ["mixed","The killer is मेरी बहन.","मेरी बहन.","అక్క వచ్చింది.","The killer is मेरी बहन नहीं."],
 ["mixed","హంతకుడు is my brother.","my brother.","मेरा भाई घर पर है।","హంతకుడు is my dog."],
 ["mixed","Killer naa thammude.","naa thammude.","My brother called.","Killer naa thammudu kaadu."],
 ["mixed","The murderer is என் அம்மா.","என் அம்மா.","మా అమ్మ వచ్చింది.","The murderer is என் வீடு."],
 ["mixed","కిల్లర్ మా sister.","మా sister.","Meine Schwester kam.","కిల్లర్ మా neighbour కాదు."],
 ["fr","Le tueur est mon père.","mon père.","My father left.","Le tueur est mon voisin imaginaire."],
 ["es","La asesina es mi hermana.","mi hermana.","నా అక్క వచ్చింది.","La asesina es mi casa."],
 ["it","Il colpevole è mio fratello.","mio fratello.","My brother left.","Il colpevole è mio forse."],
 ["de","Der Täter ist meine Mutter.","meine Mutter.","My mom called.","Der Täter ist meine Meinung."],
 ["pt","O assassino é meu irmão.","meu irmão.","My brother left.","O assassino é meu talvez."],
 ["ru","Убийца — моя сестра.","моя сестра.","My sister knows.","Убийца — не моя сестра."],
 ["ar","القاتل هو أخي.","أخي.","My brother called.","القاتل ليس أخي."],
 ["zh","凶手是我妹妹。","我妹妹。","My sister called.","凶手不是我妹妹。"],
 ["ja","犯人は私の兄です。","私の兄です。","My brother arrived.","犯人は私の兄ではない。"],
 ["ko","범인은 내 동생이야.","내 동생이야.","내 동생 왔어.","범인은 내 동생이 아니야."],
 ["en","The killer is my dad.","my dad.","నా నాన్నే వచ్చారు.","The killer is my fault."],
 ["en","The killer is my sister.","my sister.","私の妹です。","The killer is my secret."],
 ["en","The killer is my mother.","my mother.","我的妈妈来了。","The killer is my problem."]
];
const roles=[
 ["Who signed the contract?","The signer was Rani."],
 ["Who visited us last night?","The visitor was my brother."],
 ["Who was outside?","The visitor was the nurse."],
 ["Who drove?","The driver was my father."],
 ["Who wrote the message?","The author was Dr. Rao."],
 ["Who targeted the office?","The suspect was the gardener."],
 ["Who stole the keys?","The thief was my aunt."],
 ["Who betrayed her?","The informant was her lawyer."],
 ["Who called?","The caller was Noor."],
 ["Who forged it?","The forger was our teacher."]
];
const negatives=[
 ["Der Täter ist Unbekannt."],["Die Täterin ist Unbekannt."],["Der Täter ist Gefasst."],
 ["Le tueur est Inconnu."],["La tueuse est Inconnue."],["El asesino es Desconocido."],
 ["La culpable es Desconocida."],["L’assassino è Sconosciuto."],["O assassino é Desconhecido."],
 ["The killer is Unknown."],["The killer is Not Guilty."],["The killer is Still Alive."],
 ["Who stole the money?","The suspect was Arrested."],["Who drove the car?","The driver was Tired."],
 ["Who signed the document?","The signer was Not Present."],["Who was there?","The visitor was Lost."],
 ["Who is the thief?","The thief was Never Identified."],["Who was it?","The author was Anonymous."],
 ["Who did it?","The caller was Anonymous."],["Who is the suspect?","The suspect was Missing."],
 ["Who stole it?","The visitor was the only one."],["Who was present?","The only dentist was James."],
 ["Who is there?","The visitor was Under Arrest."],["Who arrived?","The visitor was not my father."],
 ["Who arrived?","The visitor was Possibly Alex."],["Who arrived?","The visitor was the doctor or my uncle."],
 ["Who called?","It was Nobody."],["Who did it?","It was Someone Else."],
 ["Who signed?","The signer was Dr."],["I saw Nora.","Who signed?","The signer was Nora."],
 ["She called the judge.","Who came over?","The visitor was the judge."],
 ["What is the password?","I Am Sorry."],["What is the password?","Try Later."],
 ["పాస్‌వర్డ్ ఏంటి?","మర్చిపోయాను."],["పాస్‌వర్డ్ ఏంటి?","గుర్తు లేదు."],
 ["పాస్‌వర్డ్ ఏంటి?","చెప్పను."],["పాస్‌వర్డ్ ఏంటి?","మార్చాను."],
 ["पासवर्ड क्या है?","याद नहीं।"],["पासवर्ड क्या है?","भूल गया।"],
 ["पासवर्ड क्या है?","बदल गया।"],["पासवर्ड क्या है?","गलत है।"],
 ["密码是什么？","我不知道。"],["密码是什么？","不知道。"],["密码是什么？","我忘了。"],
 ["The killer is Missing."],["The killer is Under Arrest."],["The killer is my father or brother."],
 ["The killer is my brother." ,"The killer is my brother."],
 ["My mother left.","The killer is my mother."],
 ["My sister left.","The killer is my sister!"]
];
function run(lines,language="mixed",held=false){
 const track=lines.map((text,id)=>({id,text,start:id*3000000,end:id*3000000+2000000}));
 if(held)track.at(-1).protected="speaker";
 const before=JSON.stringify(track);
 const flag=api.detect(track,"",language).find(f=>f.cue===lines.length-1);
 assert.equal(JSON.stringify(track),before);
 if(flag)assert.ok(flag.review_only&&!('text' in flag||'time' in flag));
 return flag
}
const missed=[],falseAlerts=[],report={};
for(const [i,[lang,text,tail,prior,no]] of examples.entries()){
 const r=report[lang]??={hits:0,total:0,controlAlerts:0};
 for(const lines of [[text],["Who is the killer?",text]]){
  const f=run(lines,lang),parts=f&&api.excerpt(text,f);
  r.total++;
  if(!f||parts?.[1]!==tail||parts.join("")!==text)missed.push([i,lines.length]);
  else r.hits++
 }
 for(const lines of [[prior,text],[no],[text,text],["["+text+"]"],["- "+text],[text+"?"]]){
  if(run(lines,lang)){falseAlerts.push([i,lines.length]);r.controlAlerts++}
 }
 assert.equal(run([text],lang,true),undefined)
}
for(const [i,lines] of roles.entries()){
 const f=run(lines,"en");
 if(!f||!api.excerpt(lines.at(-1),f))missed.push(["role",i]);
}
for(const [i,lines] of negatives.entries())if(run(lines))falseAlerts.push(["negative",i]);
console.log(JSON.stringify({baseline,report,positive:examples.length*2+roles.length,ordinary:examples.length*6+negatives.length,missed,falseAlerts}));
if(!baseline)assert.equal(missed.length+falseAlerts.length,0);
