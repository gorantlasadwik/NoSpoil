import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
const source=fs.readFileSync('web/languages.js','utf8');
const api=vm.runInNewContext(source+'\ndialogueReview',{document:{getElementById:()=>null},Intl});
const codes=Array.from(api.codes);
const catalog=Object.keys(JSON.parse(fs.readFileSync('tools/speech-packs.json','utf8')).names);
assert.equal(new Set(codes).size,codes.length);
assert.deepEqual(catalog.filter(code=>!codes.includes(code)),[]);
const localeTags=JSON.parse(source.match(/const codes=(\[.*?\]);/)[1]);
const cues=lines=>lines.map((text,i)=>({id:i+1,text,start:i*2000000,end:i*2000000+1500000}));
let tested=0;
const check=(lines,n,lang,terms='',rule=null)=>{
 const input=cues(lines), before=JSON.stringify(input);
 const response=api.detect(input,terms,lang,rule);
 assert.equal(response.length,n,JSON.stringify({lang,lines,response}));
 assert.equal(JSON.stringify(input),before);
 for(const flag of response){
  assert.equal(flag.review_only,true);
  assert.ok(Object.keys(flag).every(k=>['cue','reason','question','answer','review_only'].includes(k)));
 }
 tested++;
};
const custom={question:'Niv | Zir',answer:'Wæn',exclude:'vot'};
for(const lang of [...localeTags,'mixed','other','und','x-private']){
 check(['Niv?','Wæn Boro.'],1,lang,'',custom);
 check(['Niv?','Wæn vot Boro.'],0,lang,'',custom);
 check(['Wæn Boro.','Zir?','Wæn Boro.'],0,lang,'',custom);
 check(['Zir?','Wæn Boro?'],0,lang,'',custom);
 check(['Niv?','[Wæn Boro.]'],0,lang,'',custom);
 check(['కిరణ్','కిరణ్'],1,lang,'కిరణ్');
 check(['Ｃａｆé','Cafe\u0301'],1,lang,'Café');
 check(['阮在这儿。'],1,lang,'阮');
 check(['నిన్ను చూశాను'],0,lang,'నిన్న');
 check(['Zir?','Wæn Boro.'],0,lang);
}
const input=cues(['Someone was speaking.','Who was it?','It was my father.']);
input[0].end=2200000;
assert.equal(api.detect(input,'','en').length,0,'overlapping question');
const prior=cues(['Who was it?','It was my father.']);
prior[1].start=prior[0].end+5000001;prior[1].end=prior[1].start+1000000;
assert.equal(api.detect(prior,'','en').length,0,'expired question');
for(const text of ['<i>It was my father.</i>','It was my\nfather.', '— It was my father.', '♪ It was my father.', '[It was my father.]']){
 check(['Who was it?',text],0,'en');
}
const fixture=cues(['నా అక్క.','ఎవరు?','నా అక్క.','Who was it?','It was my father.']);
for(let i=0;i<fixture.length;i++){
 const answer=api.detect(fixture.slice(0,i+1),'','mixed');
 const expanded=api.detect([...fixture,...cues(['It was my father.']).map(c=>({...c,id:6,start:12000000,end:13000000}))],'','mixed');
 assert.equal(JSON.stringify(answer),JSON.stringify(expanded.filter(x=>x.cue<=i+1)));
}


for(const [before,term,spelling,after] of [
 ['X ','A\u030Asa','Åsa','!'],['何か','山','山','だった'],['ఇదే ','లక్ష్మి','లక్ష్మి','.'],
 ['اسمي ','عَلِيّ','علي','؟'],['🙂 ','Ｆｏｘ','fox',' 🙂'],['한글 ','가','가','.']
]){
 const raw=before+term+after;
 const excerpt=api.excerpt(raw,{reason:"first_occurrence"},spelling);
 assert.ok(excerpt,raw);
 assert.equal(excerpt.join(''),raw);
 assert.equal(excerpt[1],term);
}
const embedded='ఆమె ఎవరు?   నా అక్క.';
assert.equal(api.excerpt(embedded,{reason:"question_and_answer"})[1],'నా అక్క.');
assert.equal(api.excerpt('Lee and Lin.',{reason:"first_occurrence"},'Lee\nLin'),null);
assert.equal(api.excerpt('Sam.',null),null);

check(['నా అక్క.','誰？','私の姉。'],1,'en');
check(['నా అక్క.','誰？','私の姉。'],0,'mixed');
check(['నా అక్క.','Who came?','My sister.'],0,'mixed');

console.log(JSON.stringify({builtInRules:codes.length,speechRoutes:catalog.length,selectorTags:localeTags.length,interfaceCases:tested,priorOverlap:true,expiry:true,futureDialogueIgnored:true,contentFreeReview:true,semanticQualification:false}));
