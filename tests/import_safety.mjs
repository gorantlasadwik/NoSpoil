// Exercise the same pure helpers that ship with Companion.
import fs from "node:fs";
import vm from "node:vm";
import assert from "node:assert/strict";
const js=fs.readFileSync("web/companion/companion.js","utf8");
function extract(name){
 const start=js.indexOf("function "+name+"(");
 assert.ok(start>=0);
 return vm.runInNewContext("("+js.slice(start,js.indexOf("\n}",start)+2)+")")
}
const gaps=extract("translationGaps"),match=extract("rememberedLine");
const stamp=i=>"00:00:"+String(i).padStart(2,"0")+",000";
const blocks=Array.from({length:10},(_,i)=>[i+1,stamp(i)+" --> "+stamp(i+1),"Line "+i].join("\n"));
const blank=i=>blocks[i].split("\n").slice(0,2).join("\n");
const sample=changes=>Object.assign([...blocks],changes).join("\n\n")+"\n";
const partial=sample({3:blank(3)});
assert.equal(gaps(partial).gaps,1);
assert.equal(gaps(partial.replaceAll("\n","\r\n")).text,blocks.filter((_,i)=>i!==3).join("\n\n")+"\n");
for(const changes of [{},{0:blank(0)},{9:blank(9)},{3:blank(3),4:blank(4)},{3:blank(3).replace("4\n","42\n")},
 {3:blank(3).replace(stamp(3),stamp(4))},{3:blank(3).replace(stamp(3),stamp(2))},
 {3:blank(3).replace(stamp(3),"99:77:99,000")},{3:blank(3),4:"unexpected text"}]){
 assert.equal(gaps(sample(changes)),null)
}
const track=["మనం ఇంటికి వెళ్దాం.","Test line!","Here we go again.","Here we go.","一起回家吧。","L’heure est arrivée."].map((text,start)=>({text,start}));
for(const [s,i] of [["మనం ఇంటికి వెళ్దాం",0],["test LINE",1],["we go again",2],["一起回家",4],["l'heure est arrive\u0301e",5]]){
 assert.equal(match(s,track),track[i])
}
for(const s of ["","here we go","line","we go","Test li","1234","一起回","a".repeat(161)])assert.equal(match(s,track),null);
assert.equal(match("Test line",[...track,track[1]]),null);
assert.equal(match("Test line",[...track,{text:"Test line again",start:700}]),null);
assert.equal(match("Test line",[{text:"Test line",start:864001e6}]),null);
console.log("PASS safe SRT gap recovery, strict timing, ambiguity, Unicode and sync bounds");
