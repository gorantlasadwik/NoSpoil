const fs=require("node:fs"), vm=require("node:vm"),assert=require("node:assert/strict");
const dialogueReview=vm.runInNewContext(fs.readFileSync("web/languages.js","utf8")+"\ndialogueReview");
const cases=[
["కిల్లర్ ఎవరు?","మా నాన్నే."],["Who is the killer?","మా అన్నయ్యే."],["అసలు killer ఎవరు","నా తమ్ముడే"],["killer evaru","maa nanna"],["Who killed him?","naa annayya"],["అసలు దొంగ ఎవరు?","My brother."],["Who was the killer?","నా తండ్రి."],["హంతకుడు ఎవరు","మా నాన్న"],["killer evaru?","my brother"],["ఎవరు చంపారు?","My sister."],
["అసలు killer ఎవరు","మా నాన్న కాదు"],["killer evaru","maybe my dad"],["Who was the killer?","maa nanna kaadu"],["ఎవరు వచ్చారు","మా నాన్న"],["Who is the killer?","నాకు తెలియదు"],["killer evaru?","my brother's friend might know"],["హంతకుడు ఎవరు","నాన్న వచ్చారు"],["killer evaru","maa nanna?"],["అసలు killer ఎవరు","మా నాన్న అని అనుకుంటా"],["killer evaru","my father or sister"]];
const rows=cases.map((pair,i)=>[i,dialogueReview.detect(pair.map((text,id)=>({text,id,start:id*2e6,end:id*2e6+1e6})),"","te").length]);
assert.deepEqual(rows.filter(([i,n])=>!!n!==(i<10)),[]);
const cue=(id,text,start)=>({id,text,start,end:start+1000000});
for(const [i,pair] of cases.slice(2,4).entries()){
 assert.equal(dialogueReview.detect([cue(1,pair.join(" "),0)],"","te").length,1);
 assert.equal(dialogueReview.detect([cue(1,pair[0],0),cue(2,pair[1],8000000)],"","te").length,0)
}
for(const [i,answer] of ["మై బ్రదర్","నా ఫాదర్","my sister"].entries()){
 const pair=[cue(1,"కిలర్ ఎవరు",0),cue(2,answer,1500000)];
 assert.equal(dialogueReview.detect(pair,"","te").length,1)
}
console.log("PASS 3 mixed transliteration cases");
console.log("PASS 10 positive, 10 negative, 2 single-window, 2 stale-context Telugu / mixed-language cases");
const switched=[
 ["Who is the killer","మా నాన్నే"],
 ["Who was the real murderer?","ఆమె మా అక్క"],
 ["సాక్షి ఎవరు","It was my sister."],
 ["హంతకుడుఎవరు","my father"],
 ["కిలరు ఎవరు","మై బ్రదర్"],
 ["asalu hanthakudu evaru","naa nanna"]
];
for(const [q,a] of switched){
 for(const rows of [[cue(1,q,0),cue(2,a,1600000)],[cue(1,q+" "+a,0)]]){
  assert.equal(dialogueReview.detect(rows,"","te").length,1,q+" "+a)
 }
}
for(const answer of ["మా నాన్న కాదు","It was not my father","my mother?","బహుశా మా అక్క","my sister told me","నా ఫాదర్ లేదా మా అమ్మ"]){
 assert.equal(dialogueReview.detect([cue(1,"Who is the killer",0),cue(2,answer,1500000)],"","te").length,0,answer)
}
console.log("PASS 12 switched-language positives and 6 negatives");
