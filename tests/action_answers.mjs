// Test the question/answer relationship and exact original-language highlight.
// The pre-existing five misses live separately in research/challenge.py.
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
const api=vm.runInNewContext(fs.readFileSync(process.argv[2]||"web/languages.js","utf8")+"\ndialogueReview",{Intl});
const yes=[
 ["Where did he see her?","He saw her near the north tower.","near the north tower."],
 ["Where did they find it?","They found it inside the abandoned warehouse.","inside the abandoned warehouse."],
 ["Where did you meet him?","We met him behind the old station.","behind the old station."],
 ["What did you find?","I found a torn photograph.","a torn photograph."],
 ["What did they discover?","They discovered the missing passport.","the missing passport."],
 ["What did she uncover?","She uncovered an old diary.","an old diary."],
 ["What did he recover?","He recovered the original recording.","the original recording."],
 ["What did she buy?","She bought a silver mask.","a silver mask."],
 ["What did you purchase?","We purchased a crystal crown.","a crystal crown."],
 ["What did you draw?","I drew the castle.","the castle."],
 ["What did she sketch?","She sketched the skyline.","the skyline."],
 ["What did he paint? He painted the moon.","the moon."],
 ["Who stole the ring?","The culprit was a raven.","a raven."],
 ["Who took the money?","The thief was a monkey.","a monkey."],
 ["Who opened the gate?","The intruder was the dog.","the dog."],
 ["ఆమె ఏం కొంది?","ఆమె వెండి కిరీటం కొంది.","వెండి కిరీటం"],
 ["అతను ఏమి కనుగొన్నాడు?","అతను పాత డైరీ కనుగొన్నాడు.","పాత డైరీ"],
 ["ఆమె ఏం కొంది?","She bought a diamond necklace.","a diamond necklace."],
 ["What did she buy?","ఆమె బంగారు ఉంగరం కొంది.","బంగారు ఉంగరం"],
 ["What did he find?","అతను the passport కనుగొన్నాడు.","the passport"]
];
const no=[
 ["Where did you see him?","I saw her in the west wing."],
 ["Where did you see her?","He saw her in the east wing."],
 ["Where did you meet him?","I met him in the morning."],
 ["Where did they see it?","They saw it on the news."],
 ["Where did she see it?","She saw it in the distance."],
 ["Where did you see it?","I saw it in the first place."],
 ["Where did you see it?","I saw it in the dark."],
 ["Where did you see it?","I saw it by the way."],
 ["What did he find?","I found the notebook."],
 ["What did she find?","She bought the necklace."],
 ["What did you find?","I found the time."],
 ["What did she buy?","She bought a coffee."],
 ["What did he find?","He found the answer."],
 ["What did you find?","I found my keys."],
 ["What did they find?","They found nothing."],
 ["What did they buy?","They bought a glass of water."],
 ["What did they buy?","They bought a glass."],
 ["What did you buy?","I bought ordinary shoes."],
 ["What did he find?","He found a photograph and a key."],
 ["What did she find?","She found the document?"],
 ["What did you paint?","I painted the wall."],
 ["What did they paint?","They painted the house."],
 ["What did he find?","He found it difficult."],
 ["What did he find?","He found the letter, maybe."],
 ["What did you draw?","I drew the wrong conclusion."],
 ["What did you find?","I found the letter. Or did I?"],
 ["Who took it?","The thief was a man."],
 ["Who called?","The thief was an owl."],
 ["Who stole it?","The culprit was an unknown animal."],
 ["Who took the ring?","The thief was either a dog or a cat."],
 ["Who stole it?","The thief was not a bird."],
 ["Who stole it?","The thief was a dog walker."],
 ["Who stole it?","The thief was a Raven fan."],
 ["ఆమె ఏం కొంది?","అతను బంగారు ఉంగరం కొన్నాడు."],
 ["ఆమె ఏం కొంది?","ఆమె బంగారు ఉంగరం కొనలేదు."],
 ["What did he find?","అతను పాత డైరీ కనుగొనలేదు."],
 ["What did she buy?","ఆమె బియ్యం కొంది."],
 ["What did he buy?","అతను బంగారు ఉంగరం కాదు."],
 ["She had a gold necklace.","ఆమె ఏం కొంది?","ఆమె వెండి నెక్లెస్ కొంది."],
 ["The old castle is closed.","What did he paint?","He painted the castle."],
 ["The fox disappeared.","Who stole the bread?","The culprit was a fox."],
 ["The diary is real.","అతను ఏమి కనుగొన్నాడు?","అతను పాత డైరీ కనుగొన్నాడు."],
 ["పాస్‌పోర్ట్ దొరికింది.","What did he recover?","He recovered the passport."]
];
function inspect(lines,mode=""){
 const cues=lines.map((text,i)=>({id:i+1,text,start:3000000*i,end:3000000*i+2000000}));
 if(mode==="protected")cues.at(-1).protected="speaker";
 if(mode==="overlap")cues.at(-1).start=cues[0].end-1;
 if(mode==="late")cues.at(-1).start+=9000000,cues.at(-1).end+=9000000;
 const snapshot=JSON.stringify(cues);
 const flag=api.detect(cues,"","mixed").find(f=>f.cue===cues.length);
 assert.equal(JSON.stringify(cues),snapshot);
 if(!flag)return;
 assert.ok(flag.review_only&&!('text' in flag||'time' in flag));
 const parts=api.excerpt(lines.at(-1),flag);
 if(!parts&&process.argv[2])return "no excerpt";
 assert.equal(parts?.join(""),lines.at(-1));
 return parts[1]
}
const misses=[],alerts=[];
for(const [i,row] of yes.entries()){
 const lines=row.slice(0,-1);
 if(inspect(lines)!==row.at(-1))misses.push(i);
 for(const mode of lines.length===2?["protected","overlap","late"]:["protected"])
  if(inspect(lines,mode))alerts.push([i,mode]);
 if(inspect([...lines,...lines]))alerts.push([i,"repeat"])
}
for(const [i,row] of no.entries())if(inspect(row))alerts.push(i);
console.log(JSON.stringify({positive:yes.length,ordinary:no.length,misses,alerts}));
if(!process.argv[2])assert.equal(misses.length+alerts.length,0);
