"use strict";
const $=id=>document.getElementById(id);
const originOfPlayer=document.body.dataset.player;
let video="",frame=null,at=null,received=0,enabled=false,shift=0,epoch=0;
let worker=null,timeout=null,abortParse=null,cues=[],ends=[];
let scan=null,flags=[],selected=0;
function closeReview(){
 $("confirm").hidden=$("suggestions").hidden=true;
 $("example").replaceChildren();
 $("description").textContent="";
 selected=0
}
function inspect(){
 const flag=flags[selected];
 const item=flag&&cues[flag.cue-1];
 const box=$("example");
 box.replaceChildren();
 $("next").disabled=flags.length<=1;
 if(!item){
  $("description").textContent="No suggestions. The check can miss reveals.";
  return
 }
 const parts=dialogueReview.excerpt(item.text,flag);
 $("description").textContent="Suggestion "+(selected+1)+" of "+flags.length+" · Cue "+item.id+" · "+flag.reason.replaceAll("_"," ");
 if(!parts){box.textContent=item.text;return}
 const mark=document.createElement("mark");
 mark.textContent=parts[1];
 box.append(parts[0],mark,parts[2])
}
function checkTrack(source,token){
 $("analysis").textContent="Checking dialogue locally…";
 const done=result=>{
  if(token!==epoch)return;
  scan=null;
  if(!Array.isArray(result)){
   $("analysis").textContent="Check interrupted. Original captions are still available.";
   return
  }
  flags=result;
  $("analysis").textContent="Local check complete. Timing unchanged.";
  $("review").disabled=false
 };
 try{scan=dialogueReview.scan([cues,"","mixed"],source,done,()=>done(null))}
 catch{done(null)}
}
$("review").onclick=()=>{
 closeReview();$("confirm").hidden=false;$("cancel").focus()
};
$("reveal").onclick=()=>{
 $("confirm").hidden=true;$("suggestions").hidden=false;inspect();$("done").focus()
};
$("next").onclick=()=>{selected=(selected+1)%flags.length;inspect()};
$("done").onclick=$("cancel").onclick=()=>{closeReview();$("review").focus()};
document.addEventListener("keydown",event=>{
 if(event.key==="Escape"&&(!$("confirm").hidden||!$("suggestions").hidden))$("cancel").click()
});
function videoId(input){
 let id=input.trim();
 if(/^https:\/\//i.test(id)){
  let u;
  try{u=new URL(id)}catch{return ""}
  if(u.username||u.password||u.port)return "";
  if(u.hostname==="youtu.be")id=u.pathname.slice(1);
  else if(["youtube.com","www.youtube.com","m.youtube.com"].includes(u.hostname))
   id=u.pathname==="/watch"?u.searchParams.get("v"):u.pathname.match(/^\/(?:shorts|embed)\/([^/]+)$/)?.[1];
  else return ""
 }
 return /^[A-Za-z0-9_-]{11}$/.test(id||"")?id:""
}
const correction=attachAlignment(()=>cues,render);
function render(){
 const now=at===null?null:Math.round(correction.subtitle(at-shift)*1e6);
 const active=[];
 if(enabled&&now!==null&&!document.hidden&&performance.now()-received<700){
  let left=0,right=ends.length;
  while(left<right){
   const mid=(left+right)>>1;
   if(ends[mid]<=now)left=mid+1;else right=mid
  }
  for(let i=left;i<cues.length&&cues[i].start<=now;i++)if(now<cues[i].end)active.push(cues[i].text)
 }
 const text=active.join("\n");
 if($("caption").textContent!==text)$("caption").textContent=text;
}
function setEnabled(state){
 enabled=state&&!!cues.length;
 $("toggle").setAttribute("aria-pressed",String(enabled));
 $("toggle").textContent=enabled?"Hide captions":"Show captions";
 render()
}
function resetTrack(){
 correction.clear();
 epoch++;abortParse?.();abortParse=null;worker?.terminate();worker=null;clearTimeout(timeout);
 scan?.cancel();scan=null;flags=[];closeReview();$("analysis").textContent="";$("review").disabled=true;
 cues=[];ends=[];shift=0;$("offset").textContent="0.0 s";setEnabled(false);
 for(const id of ["toggle","earlier","later"])$(id).disabled=true;
 $("ready").textContent="Choose the file for this edition."
}
function options(show){
 if(!show)closeReview();
 $("choices").hidden=!show;$("options").setAttribute("aria-expanded",String(show))
}
function stop(reason=""){
 video="";at=null;resetTrack();frame?.remove();frame=null;
 $("file").value="";$("clock").textContent="Connecting…";
 $("session").hidden=true;$("start").hidden=false;
 $("message").textContent=reason;options(true);$("url").focus()
}
$("start").onsubmit=e=>{
 e.preventDefault();
 const key=videoId($("url").value);
 if(!key){$("message").textContent="Enter a valid YouTube video ID or HTTPS link.";return}
 video=key;received=performance.now();
 frame=document.createElement("iframe");
 frame.title="YouTube player";
 frame.allowFullscreen=true;frame.src=originOfPlayer+"/#"+key;
 $("screen").replaceChildren(frame);$("message").textContent="";
 $("start").hidden=true;$("session").hidden=false;$("options").focus()
};
$("stop").onclick=()=>{$("url").value="";stop()};
$("options").onclick=()=>options($("choices").hidden);
$("file").onchange=async()=>{
 resetTrack();
 const token=epoch,file=$("file").files[0];
 if(!file)return;
 $("ready").textContent="Reading locally…";
 try{
  if(file.size>8388608)throw Error();
  const source=new TextDecoder("utf-8",{fatal:true}).decode(await file.arrayBuffer());
  if(token!==epoch)return;
  worker=new Worker("engine.js");
  const result=await new Promise((resolve,reject)=>{
   abortParse=reject;timeout=setTimeout(reject,12000);worker.onerror=reject;
   worker.onmessage=event=>resolve(event.data.result);
   worker.postMessage({id:1,request:{source,export:false}})
  });
  if(token!==epoch)return;
  if(!result?.track?.cues?.length)throw Error();
  cues=result.track.cues;
  let high=0;
  ends=cues.map(c=>high=Math.max(high,c.end));
  $("ready").textContent="Track ready. Check the edition before showing.";
  for(const id of ["toggle","earlier","later"])$(id).disabled=false;
  checkTrack(source,token)
 }catch{
  if(token===epoch)$("ready").textContent="Use a valid UTF-8 SRT or WebVTT up to 8 MiB."
 }finally{
  if(token===epoch){clearTimeout(timeout);worker?.terminate();worker=null;abortParse=null}
 }
};
$("toggle").onclick=()=>setEnabled(!enabled);
for(const [id,n] of [["earlier",-.5],["later",.5]])$(id).onclick=()=>{
 shift=Math.max(-60,Math.min(60,shift+n));
 $("offset").textContent=shift.toFixed(1)+" s";render()
};
addEventListener("message",event=>{
 if(!frame||event.origin!==originOfPlayer||event.source!==frame.contentWindow)return;
 const msg=event.data;
 if(!msg||msg.id!==video||typeof msg.state!=="string")return;
 if(msg.state==="error"){stop("Embed or playback clock unavailable. Use a permitted file or the manual companion.");return}
 received=performance.now();at=null;
 if(["playing","paused"].includes(msg.state)&&Number.isFinite(msg.at)&&Number.isFinite(msg.duration)&&
    (msg.rate??1)>0&&(msg.rate??1)<=16&&msg.at>=0&&msg.duration>0&&msg.duration<=864000&&msg.at<=msg.duration)at=msg.at;
 const label=at===null?(msg.state==="ended"?"Ended":"Waiting for playback"):msg.state==="playing"?"Following video":"Paused";
 if($("clock").textContent!==label)$("clock").textContent=label;
 render()
});
setInterval(()=>{
 if(!frame||document.hidden)return;
 if(performance.now()-received>700){
  at=null;render();
  if($("clock").textContent!=="Connecting…"||performance.now()-received>12000)
   $("clock").textContent="Clock unavailable"
 }
},150);
addEventListener("keydown",e=>{if(e.altKey&&e.key.toLowerCase()==="o")setEnabled(false)});
document.addEventListener("visibilitychange",()=>{at=null;closeReview();render()});
addEventListener("pagehide",()=>stop());
