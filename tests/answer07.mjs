// Second authored challenge, now part of regression coverage. The first run is
// retained in evidence/dialogue-new-07.jsonl. No independent annotations.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import vm from 'node:vm';
const source=fs.readFileSync('web/languages.js','utf8');
const api=vm.runInNewContext(source+'\ndialogueReview',{document:{getElementById:()=>null},Intl});
const sets={
 te:[
  [1,'ఆ రాత్రి నిన్ను కాపాడింది ఎవరు?','మా పెద్దమ్మ.'],
  [1,'ఆమెవరు?','నా అన్న కూతురు.'],
  [1,'కారు నడిపింది ఎవరు?','మా బావ.'],
  [1,'నీకు ఫోన్ చేసింది ఎవరు?','మా మామయ్య గారు.'],
  [1,'ఆ మనిషి ఎవరు?','అతనే రవి.'],
  [1,'ఎవరు వచ్చారు?','మన డాక్టర్.'],
  [1,'అందులో గెలిచిందెవరు?','మా అమ్మాయి.'],
  [1,'ఎవరది?','నా మిత్రుడు.'],
  [1,'అతను ఎవరు?','నా తమ్ముడే.'],
  [1,'ఆమె ఎవరు?','మా వదిన.'],
  [0,'ఆమె ఎవరు?','మా అత్త కాదు.'],
  [0,'అక్కడ ఎవరు?','నా సైకిల్.'],
  [0,'ఎవరు వచ్చారు?','నా బావ ఇంకా రాలేదు.'],
  [0,'సాక్షి ఎవరు?','నా మిత్రుడు వెళ్ళాడు.'],
  [0,'నా కుమార్తె అక్కడే ఉంది.','అక్కడ ఎవరు?','నా కుమార్తె.'],
  [0,'ఏది ఎవరిది?','నా తాళం.'],
  [0,'ఆమె ఎవరు?','నా సోదరి కాదనుకుంటా.'],
  [0,'ఆయన ఎవరు?','మా నాన్న వయసు.'],
  [0,'ఎవరు?','మా మేనేజర్ అనుకుంటా.'],
  [0,'అతను ఎవరు?','నా దగ్గర అడుగు.']
 ],
 mixed:[
  [1,'Who was hiding?','నా బాబాయి.'],
  [1,'Evaru adigaaru?','My uncle.'],
  [1,'Who saw them?','Maa anna.'],
  [1,'Who left this?','Maa amma.'],
  [1,'Who is at the gate?','Naa cousin.'],
  [1,'Who was driving?','మా క్యాబ్ డ్రైవర్.'],
  [1,'పాట పాడింది ఎవరు?','It was the teacher.'],
  [1,'ఆమె ఎవరు?','My old roommate.'],
  [1,'Yevaru vacharu?','Mana manager.'],
  [1,'ఆ డైరెక్టర్ ఎవరు?','It was Priya Rao.'],
  [0,'నా నాన్న వచ్చారు.','Who was here?','It was my dad.'],
  [0,'My brother arrived.','వచ్చింది ఎవరు?','నా తమ్ముడు.'],
  [0,'Who saw this?','Maa amma kaavachu.'],
  [0,'Who called?','Maa boss ki telusu.'],
  [0,'Evaru?','Maa amma kadhu.'],
  [0,'Who did that?','Naa laptop charger.'],
  [0,'Who?','Maa friend office.'],
  [0,'ఎవరది?','It was a close call.'],
  [0,'Evaru?','It was my cousin or a neighbour.'],
  [0,'ఎవరు?','It was an accident.']
 ],
 en:[
  [1,'Who wrote the letter?','It was Amara.'],[1,'Who fixed it?','My flatmate.'],
  [1,'Who rang the bell?','Our gardener.'],[1,'Who is outside?','My stepfather.'],
  [1,'Who got there first?','It was the pilot.'],[1,'Who told her?','My little brother.'],
  [0,'Who can tell?','It was Winter.'],[0,'Who did it?','It was my day off.'],
  [0,'Who owns this?','My theory is wrong.'],[0,'Who was last?','My brother thinks my aunt.'],
  [0,'Who handled this?','It was New York.'],[0,'Who hired me?','My father retired.']
 ],
 other:[
  [1,'es','¿Quién escribió la carta?','Fue mi abuelo.'],[0,'es','¿Quién volvió?','Era el invierno.'],
  [1,'fr','Qui a trouvé la clef ?','Mon voisin.'],[0,'fr','Qui ?','Mon manteau.'],
  [1,'hi','वहाँ कौन था?','मेरा दोस्त।'],[0,'hi','कौन है?','मेरी चाबी।'],
  [1,'ta','அங்கே யாரு?','என் அப்பா.'],[0,'ta','யார் வந்தது?','என் பை.'],
  [1,'ko','누가 왔지?','내 엄마야.'],[0,'ko','누구야?','내 시계.'],
  [1,'zh','门外是谁？','是我弟弟。'],[0,'zh','门外是谁？','是我的车。'],
  [1,'ja','誰なの？','僕の母です。'],[0,'ja','誰なの？','僕の靴。'],
  [1,'de','Wer war dabei?','Mein Onkel.'],[0,'de','Wer war das?','Mein Handy.'],
  [1,'ar','من اتصل؟','كان صديقي.'],[0,'ar','من هناك؟','كان البرد قارسًا.'],
  [1,'ru','Кто пришёл?','Моя дочь.'],[0,'ru','Кто ушёл?','Это было лето.'],
  [1,'nl','Wie was daar?','Mijn moeder.'],[0,'nl','Wie was dat?','Het was koud.'],
  [1,'pl','Kto dzwonił?','Moja mama.'],[0,'pl','Kto dzwonił?','Moja torba.'],
  [1,'fi','Kuka soitti?','Se oli Liisa.'],[0,'fi','Kuka tuli?','Se oli tiistai.'],
  [1,'tr','Kim aradı?','Benim annem.'],[0,'tr','Kim aradı?','Benim çantam.']
 ]
};
for(const [group,examples] of Object.entries(sets)){
 const summary={group,positive:0,ordinary:0,misses:[],falseAlerts:[]};
 for(const [index,[positive,...tokens]] of examples.entries()){
  const code=group==='other'?tokens.shift():group;
  const cues=tokens.map((text,i)=>Object.freeze({id:i+1,text,start:i*2200000,end:i*2200000+2000000}));
  const flags=api.detect(Object.freeze(cues),"",code);
  assert.ok(flags.every(f=>f.review_only&&!('time' in f)));
  summary[positive?'positive':'ordinary']++;
  if(positive?flags.length!==1||flags[0].cue!==tokens.length:flags.length)summary[positive?'misses':'falseAlerts'].push([index,code]);
 }
 console.log(JSON.stringify(summary));
 assert.deepEqual(summary.misses,[]);assert.deepEqual(summary.falseAlerts,[])
}
