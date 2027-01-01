// Authored transfer probes. Synthetic examples measure the rule surface, not human judgement.
import vm from "node:vm";
import fs from "node:fs";
import assert from "node:assert/strict";
const api=vm.runInNewContext(fs.readFileSync("web/languages.js","utf8")+"\ndialogueReview",{document:{getElementById:()=>null},Intl});
const tests={
 te:[
  ["తలుపు దగ్గర ఎవరు?","మా తమ్ముడు."],
  ["ఆమె ఎవరు?","ఆమె మా పిన్ని."],
  ["పిలిచింది ఎవరు?","నా స్నేహితుడు రాము."],
  ["అతనెవరు?","అతను నా మామయ్య."],
  ["వార్త తెచ్చింది ఎవరు?","మా పొరుగింటి అమ్మాయి."],
  ["అక్కడ ఎవరున్నారు?","నా చెల్లి."],
  ["Evaru vaccharu?","Maa nanna."],
  ["Akkada yevaru?","Naa thammudu."],
  ["నిన్న చూసింది ఎవరు?","మా చిన్నాన్న."],
  ["ఎవరు వచ్చారు?","మా అన్నయ్యే."],
 ],
 mixed:[
  ["Who picked you up?","నా తమ్ముడు."],
  ["ఇక్కడికి ఎవరు వచ్చారు?","My roommate."],
  ["Evaru at the door?","My cousin."],
  ["ఇది ఎవరిది?","It was my aunt."],
  ["Who opened it?","మా driver."],
  ["यहाँ कौन आया था?","It was Leela."],
  ["Qui est arrivé ?","Mi hermano."],
  ["వచ్చిందెవరు?","My neighbour."],
  ["Who did it?","Adi maa anna."],
  ["¿Quién habló?","నా teacher."]
 ],
 other:[
  ["en","Who gave the order?","My boss."],
  ["en","Who made the call?","It was Dr Patel."],
  ["en","Who signed?","My father, Aidan."],
  ["en","Who found us?","It was the night guard."],
  ["hi","कौन आया था?","मेरे पिताजी।"],
  ["ja","誰が来たの？","私の弟。"],
  ["zh","刚才是谁？","是我妈妈。"],
  ["ta","வெளியே யார்?","என் தங்கை."],
  ["fr","Qui donc ?","C’était ma tante."],
  ["de","Wer hat angerufen?","Es war mein Vater."],
  ["es","¿Quién vino?","Fue mi primo."],
  ["ar","من دخل؟","كان أبي."],
  ["pt","Quem chegou?","Foi meu irmão."],
  ["it","Chi è arrivato?","Era mio zio."],
  ["ru","Кто звонил?","Это мой сын."],
  ["ko","누구였어?","내 여동생."],
  ["kn","ಬಂದವರು ಯಾರು?","ನನ್ನ ಅಣ್ಣ."],
  ["ml","വന്നത് ആരാണ്?","എന്റെ അമ്മ."],
  ["bn","ওখানে কে?","আমার ভাই।"],
  ["tr","Kim geldi?","Benim kuzenim."],
 ]
};
const negatives={
 te:[
  ["నాకు మా తమ్ముడు తెలుసు.","ఇక్కడ ఎవరు?","మా తమ్ముడు."],
  ["అక్కడ ఎవరు?","నా పుస్తకం."],
  ["ఎవరు వచ్చారు?","మా వాళ్ళు రాలేదు."],
  ["సాక్షి ఎవరు?","నా అక్క కావొచ్చు."],
  ["బయట ఎవరు?","మా అన్న అనుకుంటున్నాను."],
  ["ఎవరు?","నా అక్క వస్తుంది."],
  ["ఆమె ఎవరు?","మా అక్క కాదు."],
  ["ఎవరు?","మా ఇల్లు."],
  ["Evaru?","Naa friend kademo."],
  ["Evaru?","Maa akka cheppindi."],
 ],
 mixed:[
  ["Who is that?","నా friend కాదు."],
  ["అక్కడ ఎవరు?","My sister was here."],
  ["Who was that?","నా ఫోన్."],
  ["Who did it?","Maa friend maybe."],
  ["ఇది ఎవరు?","It was Monday."],
  ["Who came?","मेरी बहन नहीं।"],
  ["Who was there?","Mi madre o mi hermana."],
  ["నా చెల్లి వచ్చింది.","Who was there?","నా చెల్లి."],
  ["Who was it?","Maa sister anukuntunna."],
  ["Who was it?","నా laptop."],
 ],
 other:[
  ["en","Who was on the line?","It was Christmas."],
  ["en","Who else?","It was raining."],
  ["en","Who has it?","My best friend thinks so."],
  ["en","Who arrived?","My uncle and his wife."],
  ["en","Who checked in?","It was nearly midnight."],
  ["hi","कौन आया?","मेरी बहन आएगी।"],
  ["ja","誰だった？","私の鍵です。"],
  ["zh","谁来的？","是我的手机。"],
  ["ta","யார்?","என் வீடு."],
  ["fr","Qui est venu ?","C’était dimanche."],
  ["de","Wer ist da?","Es war kalt."],
  ["es","¿Quién vino?","Fue el lunes."],
  ["ar","من وصل؟","كان المطر شديدًا."],
  ["pt","Quem chegou?","Foi na terça-feira."],
  ["it","Chi è?","Era sabato."],
  ["ru","Кто это?","Это было давно."],
  ["ko","누구야?","내 가방."],
  ["kn","ಯಾರು?","ನನ್ನ ಮನೆ."],
  ["ml","ആരാണ്?","എന്റെ പുസ്തകം."],
  ["bn","কে?","আমার ফোন।"]
 ]
};
for(const group of Object.keys(tests)){
 const result={group,positive:tests[group].length,ordinary:negatives[group].length,misses:[],falseAlerts:[]};
 for(const [suite,wanted,errors] of [[tests,true,result.misses],[negatives,false,result.falseAlerts]]){
  for(const [index,row] of suite[group].entries()){
   const [lang,...lines]=group==="other"?row:[group,...row];
   const cues=lines.map((text,i)=>Object.freeze({text,id:i+1,start:i*2000000,end:i*2000000+1600000}));
   const found=api.detect(Object.freeze(cues),"",lang);
   assert.ok(found.every(item=>item.review_only&&!('time' in item)));
   if(wanted?found.length!==1||found[0].cue!==cues.length:found.length!==0)errors.push([index,lang]);
  }
 }
 console.log(JSON.stringify(result));
 assert.deepEqual(result.misses,[]);assert.deepEqual(result.falseAlerts,[])
}
