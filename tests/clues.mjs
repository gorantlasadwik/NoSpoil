// Author-created cue pairs, not a locked scene benchmark.
import fs from "node:fs";
import assert from "node:assert/strict";
import vm from "node:vm";
const src=fs.readFileSync(process.argv[2]||"web/languages.js","utf8");
const api=vm.runInNewContext(src+"\ndialogueReview",{Intl});
const cases=[
 ["సాక్ష్యం ఎక్కడ ఉంది?","పాత బావి దగ్గర.","పాత బావి దగ్గర."],
 ["శవాన్ని ఎక్కడ దాచారు?","వంతెన కింద.","వంతెన కింద."],
 ["దాచిన నిధి ఎక్కడుంది?","గుడి వెనుక.","గుడి వెనుక."],
 ["ఆయుధాన్ని ఎక్కడ దాచావు? అద్దం వెనుక.","అద్దం వెనుక."],
 ["Where did you hide the key?","బల్ల కింద దాచాను.","బల్ల కింద దాచాను."],
 ["Where is the missing key?","మంచం కింద ఉంది.","మంచం కింద ఉంది."],
 ["Evidence ఎక్కడ ఉంది?","Behind the mirror.","Behind the mirror."],
 ["ఆ evidence ఎక్కడ దాచారు?","bridge కింద.","bridge కింద."],
 ["హత్యాయుధం ఎక్కడ ఉంది?","తలుపు వెనకాల.","తలుపు వెనకాల."],
 ["Body ekkada dacharu?","Bridge kinda.","Bridge kinda."],
 ["Dachina nidhi ekkadundi?","Gudi venaka.","Gudi venaka."],
 ["Evidence ekkada undi?","Under the stairs.","Under the stairs."],
 ["తాళం చెవి ఎక్కడ దాచావు?","పెట్టెలో.","పెట్టెలో."],
 ["Where is the treasure?","లాకర్లో ఉంది.","లాకర్లో ఉంది."],
 ["The safe combination is 8192.","8192."],
 ["The code word was Falcon.","Falcon."],
 ["The password is Blue Lantern.","Blue Lantern."],
 ["Where is the missing key?","Under the floorboards.","Under the floorboards."],
 ["Where did she hide the evidence?","She hid it behind the mirror.","behind the mirror."],
 ["Where is the murder weapon? It is beneath the stairs.","beneath the stairs."],
 ["Where did you bury the body?","I buried it under the bridge.","under the bridge."],
 ["సీక్రెట్ కోడ్ ఏమిటి?","నీలి తామర.","నీలి తామర."],
 ["పాస్‌వర్డ్ ఏంటి?","Blue Lantern.","Blue Lantern."],
 ["రహస్య సంకేతం ఏమిటి?","తెల్ల పావురం.","తెల్ల పావురం."],
 ["What is the password?","నీలి తామర.","నీలి తామర."],
 ["What was the secret code?","It was Violet.","Violet."],
 ["What is the safe combination?","Seven four nine.","Seven four nine."],
 ["What is the code word? Black Rose.","Black Rose."],
 ["पासवर्ड क्या है?","नीला कमल।","नीला कमल।"],
 ["¿Cuál es la contraseña?","Luna Azul.","Luna Azul."],
 ["Quel est le mot de passe ?","Fleur Bleue.","Fleur Bleue."],
 ["Wie lautet das Passwort?","Blauer Mond.","Blauer Mond."],
 ["密码是什么？白莲花。","白莲花。"],
 ["暗証番号は？","７３４１。","７３４１。"]
];
const safe=[
 ["Look behind the mirror.","సాక్ష్యం ఎక్కడ ఉంది?","అద్దం వెనుక."],
 ["వంతెన దగ్గర చూడు.","Body ekkada dacharu?","Bridge kinda."],
 ["బావిలో చూశాను.","Where is the missing key?","By the well."],
 ["The old locker was open.","Where is the treasure?","లాకర్లో ఉంది."],
 ["Open the box.","Where is the missing key?","పెట్టెలో."],
 ["గుడి వెనుక చూడు.","Where is the murder weapon?","Behind the temple."],
 ["సాక్ష్యం ఎక్కడ ఉంది?","బావి దగ్గర! లేదా చెట్టు వెనుక."],
 ["Nidhi ekkadundi?","Gudi venaka."],["నిధి ఎక్కడుంది?","గుడి వెనుక."],
 ["సాక్ష్యం ఎక్కడ ఉంది?","నాకు తెలియదు."],["శవం ఎక్కడ ఉంది?","వంతెన కింద కాదు."],
 ["అమ్మ ఎక్కడ ఉంది?","గుడి వెనుక."],["నా బ్యాగ్ ఎక్కడ ఉంది?","బల్ల కింద."],
 ["Evidence ఎక్కడ ఉంది?","నా అభిప్రాయం ప్రకారం."],["Dachina nidhi ekkadundi?","Gudi venaka emo."],
 ["ఆయుధం ఎక్కడ ఉంది?","అద్దం వెనుక లేదా బల్ల కింద."],["దాచిన నిధి ఎక్కడుంది?","బహుశా గుడి వెనుక."],
 ["బావి దగ్గర చూడు.","శవం ఎక్కడ ఉంది?","బావి పక్కన."],
 ["Look at the bridge.","Evidence ఎక్కడ ఉంది?","Bridge కింద."],
 ["Evidence ఎక్కడ ఉంది?","bridge కింద ఉందా?"],["Evidence ఎక్కడ ఉంది?","I don't know."],
 ["Where is the evidence?","In the first place."],["Where is the evidence?","In the wrong hands."],
 ["Where did you hide your smile?","Behind the door."],["Where did you hide the gift?","Under the bed."],
 ["Where is the evidence?","In the absence of proof."],["Where is the evidence?","Under the circumstances."],
 ["Where is the treasure?","In the end."],["Where is the evidence?","In the eyes of law."],
 ["దాచిన నిధి ఎక్కడుంది?","[గుడి వెనుక]"],["శవం ఎక్కడ ఉంది?","బావి దగ్గర\n- కాదు."],
 ["What is the password?","I don't know."],["What is the password?","Try again."],
 ["The password is wrong."],["The password is Invalid."],["The password is case sensitive."],
 ["The code word was Forgotten."],["What is the password?","No idea."],["What is the password?","Ask Mira."],
 ["Where did she hide the evidence?","In my opinion, she did not."],
 ["Where is the key?","I don't remember."],["Where is my bag?","Under the desk."],
 ["Where is the murder weapon?","Outside."],["Where is the evidence?","Perhaps under the seat."],
 ["The murder weapon is gone."],["The password is 1234?"],["The password is not Red."],
 ["What is the secret code?","Blue or Red."],["The password is Blue Lantern.","What is the password?","Blue Lantern."],
 ["Go behind the mirror.","Where did he hide the key?","Behind the mirror."],
 ["The floorboards had been lifted.","Where is the missing key?","Under the floorboards."],
 ["పాస్‌వర్డ్ ఏంటి?","తెలియదు."],["పాస్‌వర్డ్ ఏంటి?","నాకు తెలీదు."],
 ["సీక్రెట్ కోడ్ ఏమిటి?","బహుశా నీలి తామర."],["రహస్య సంకేతం ఏమిటి?","ఏమో."],
 ["What is the password?","It changed."],["What is the password?","[Locked]"],
 ["पासवर्ड क्या है?","पता नहीं।"],["¿Cuál es la contraseña?","No sé."],
 ["Quel est le mot de passe ?","Je ne sais pas."],["Wie lautet das Passwort?","Keine Ahnung."],
 ["密码是什么？不知道。"],["暗証番号は？","わかりません。"],["Who is there?","It was Yesterday."],
 ["What is your phone number?","8192."],["What is the password?","Maybe tomorrow."],
 ["The password is Required."],["What is the password?","I Forgot."],
 ["What is the code word?","- Red\n- Blue"],["What is the code word?","<b>Blue</b>"],
 ["What is the code word?","What do you mean?"],["The password is a secret."],
 ["What is the password?","Access Denied."],["What is the password?","I Am Unsure."],
 ["What is the password?","Not Set."],["Where is the missing key?","Under review."]
];
const cues=lines=>lines.map((text,i)=>({id:i+1,text,start:3000000*i,end:3000000*i+1900000}));
function last(track){
 const copy=JSON.stringify(track);
 const f=api.detect(track,"","mixed").find(f=>f.cue===track.length);
 assert.equal(JSON.stringify(track),copy);
 if(f)assert.ok(f.review_only&&!('text' in f)&&!('time' in f));
 return f
}
const missed=[],falseAlerts=[];
cases.forEach((row,i)=>{
 const sequence=cues(row.slice(0,-1)),flag=last(sequence);
 if(!flag)return missed.push(i);
 const parts=api.excerpt(sequence.at(-1).text,flag);
 assert.equal(parts?.[1],row.at(-1));assert.equal(parts.join(""),sequence.at(-1).text);
 const held=structuredClone(sequence);held.at(-1).protected="speaker";
 assert.equal(last(held),undefined);
 if(sequence.length>1){
  const overlap=structuredClone(sequence);overlap[1].start=1200000;
  assert.equal(last(overlap),undefined)
 }
});
safe.forEach((row,i)=>{if(last(cues(row)))falseAlerts.push(i)});
console.log(JSON.stringify({positive:cases.length,ordinary:safe.length,missed,falseAlerts}));
if(!process.argv[2])assert.equal(missed.length+falseAlerts.length,0)
