"use strict";
const $=id=>document.getElementById(id),player=$("player"),form=$("review");
let queue=[],index=0,results=[],media=new Map(),url;
function say(s){$("note").textContent=s}
function openMedia(){
 player.pause();player.removeAttribute("src");player.load();player.hidden=true;
 if(url)URL.revokeObjectURL(url);
 const file=media.get(queue[index]?.id);
 if(file){url=URL.createObjectURL(file);player.src=url;player.hidden=false}
 $("start").disabled=$("end").disabled=!file
}
function step(){
 form.reset();openMedia();form.hidden=index===queue.length;
 $("download").disabled=!results.length;
 if(form.hidden){say("All items recorded. Save the completed rows.");return}
 const r=queue[index];
 $("count").textContent=(index+1)+" / "+queue.length+" · "+r.id;
 $("priorText").textContent=r.prior_dialogue||"Earlier dialogue unavailable";
 $("text").textContent=r.text;say("Word numbers start at one. Leave unobserved ranges blank.");
 $("kind").focus()
}
$("queue").onchange=async e=>{
 const file=e.target.files[0];if(!file||queue.length)return;
 try{
  if(file.size>8*1024**2)throw Error();
  const rows=(await file.text()).trim().split(/\r?\n/).map(s=>JSON.parse(s));
  const ids=new Set();
  const clean=rows.map(r=>{
   if(r.processing!==true||!r.scene||!r.edition||typeof r.text!=="string"||!r.text.trim()||
      typeof r.id!=="string"||!/^[A-Za-z0-9_-]{1,100}$/.test(r.id)||ids.has(r.id)||
      ["label","intent","prediction","span","onset_ms","reason","review","prior","break_range","speaker","access","feasible"].some(k=>r[k]!=null))throw Error();
   ids.add(r.id);
   const {id,scene,text,prior_dialogue,edition,language}=r;
   return {id,scene,text,prior_dialogue,edition,language}
  });
  queue=clean;$("queue").disabled=true;step()
 }catch{say("Queue refused. Check permission, unique IDs, edition and blank annotations.")}
};
$("files").onchange=e=>{
 const proposed=new Map();
 for(const file of e.target.files){
  const id=file.name.replace(/\.(mp4|wav|webm)$/i,"");
  if(proposed.has(id)){say("Duplicate media ID. Choose one edition.");return}
  proposed.set(id,file)
 }
 media=proposed;openMedia()
};
for(const [button,target] of [["start","a"],["end","b"]])$(button).onclick=()=>{
 if(player.readyState>=1){player.pause();$(target).value=Math.round(player.currentTime*1000)}
};
function pair(a,b,min,max){
 if(!$(a).value&&!$(b).value)return null;
 const x=$(a).valueAsNumber,y=$(b).valueAsNumber;
 if(!Number.isSafeInteger(x)||!Number.isSafeInteger(y)||x<min||y<x||y>max)throw Error();
 return [x,y]
}
form.onsubmit=e=>{
 e.preventDefault();const r=queue[index];if(!r)return;
 try{
  const words=Array.from(r.text.matchAll(/\S+/gu));
  const selected=pair("first","last",1,words.length);
  const breaks=pair("low","high",1,words.length-1);
  const onset=pair("a","b",0,Number.isFinite(player.duration)?Math.round(player.duration*1000):Number.MAX_SAFE_INTEGER);
  const label=$("kind").value,feasible=$("feasible").value==="yes";
  if(!$( "speaker").value.trim()||!$("reason").value.trim()||
      (["comic","dramatic"].includes(label)&&!selected)||(feasible&&(!selected||!breaks||!onset)))throw Error();
  const bytes=n=>new TextEncoder().encode(r.text.slice(0,n)).length;
  const last=selected&&words[selected[1]-1];
  const span=selected?[bytes(words[selected[0]-1].index),bytes(last.index+last[0].length)]:null;
  results.push({...r,label,span,break_range:breaks,onset_ms:onset,feasible,access:$("access").value==="yes",prior:$("prior").value,speaker:$("speaker").value.trim(),reason:$("reason").value.trim()});
  index++;step()
 }catch{say("Check your word numbers and time ranges. A feasible split requires a span, break range and observed timing.")}
};
$("download").onclick=()=>{
 const a=document.createElement("a");
 a.href=URL.createObjectURL(new Blob(results.map(x=>JSON.stringify(x)+"\n"),{type:"application/x-ndjson"}));
 a.download="private-review.jsonl";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)
};
