"use strict";
const $=id=>document.getElementById(id), video=$("video"), list=$("list");
let track=null, project=null, source="", name="", schedule=[], editing=false;
let history=[], redo=[], revision=0, generation=0, reviewId=0, worker, serial=0;
let manual=false, origin=0, position=0, running=false, until=null, display="", prefix=[];
let hints=[], evidence=null, evidenceRequest=0, transportId=0, projectRequest=0;
const pending=new Map();
const status=s=>$("status").textContent=s;
const seconds=us=>(us/1e6).toFixed(3);
const mode=()=>document.querySelector("input[name=mode]:checked").value;
const cue=()=>track?.cues[Number(list.value)-1];
const time=()=>manual?position+(running?(performance.now()-origin)/1000:0):video.currentTime;
let containsTelugu=false;
const protectedTrack=()=>containsTelugu||$("forced").checked||$("written").value!=="en"||$("spoken").value!=="en";
function launch(){
 const url=typeof workerCode==="string"?URL.createObjectURL(new Blob([workerCode],{type:"text/javascript"})):"engine.js";
 worker=new Worker(url);
 if(url.startsWith("blob:"))URL.revokeObjectURL(url);
 worker.onmessage=({data:{id,result}})=>{
   const cb=pending.get(id);
   if(cb){pending.delete(id);cb(result)}
 };
 const current=worker;
 worker.onerror=worker.onmessageerror=()=>{
  if(current!==worker)return;
  current.terminate();for(const cb of pending.values())cb({error:"worker_unavailable"});
  pending.clear();original();worker=null;status("Timing interrupted · Original restored. Retry when ready.")
 };
}
launch();
function engine(request){
 if(!worker)launch();
 if(pending.size>=4)return Promise.resolve({error:"Busy · try again"});
 return new Promise(resolve=>{
   const id=++serial;
   const timer=setTimeout(()=>{if(!pending.has(id))return;worker.terminate();for(const cb of pending.values())cb({error:"worker_timeout"});pending.clear();original();launch()},15000);
   pending.set(id,value=>{clearTimeout(timer);resolve(value)});worker.postMessage({id,request})
 });
}
function show(text){
 if(display===text)return;
 display=text;const box=$("captions");box.replaceChildren();
 if(text){const span=document.createElement("span");span.textContent=text;box.append(span)}
 fitCaptions()
}
function fitCaptions(){
 const stage=$("stage"),box=$("captions");
 const height=document.fullscreenElement?innerHeight:stage.clientWidth*9/16;
 const dock=!!display&&box.offsetHeight+Math.max(60,height*.18)>height;
 stage.classList.toggle("dock",dock)
}
new ResizeObserver(fitCaptions).observe($("captions"));
window.addEventListener("resize",fitCaptions);
function use(spans){
 schedule=spans;prefix=[];let end=0;
 for(const s of spans)prefix.push(end=Math.max(end,s.end));
 paint();
}
function nativeShowing(){
 return !manual&&Array.from(video.textTracks).some(t=>t.mode==="showing"&&["captions","subtitles"].includes(t.kind))
}
video.textTracks.addEventListener("change",()=>{
 transportId++;
 if(nativeShowing()){show("");status("Player captions active · external track paused")}
 else if(track)refresh()
});
function paint(mediaTime){
 const t=typeof mediaTime==="number"?mediaTime:time(),offset=Math.max(-60000,Math.min(60000,Number($("offset").value)||0));
 const at=Math.round(t*1e6)-offset*1000;
 const stamp=String(Math.floor(t/60)).padStart(2,"0")+":"+(t%60).toFixed(3).padStart(6,"0");
 if($("time").textContent!==stamp)$("time").textContent=stamp;
 if((!manual&&(!video.src||video.seeking||video.readyState<2))||!track||nativeShowing()){show("");return}
 let lo=0,hi=prefix.length;
 while(lo<hi){const mid=(lo+hi)>>1;if(prefix[mid]<=at)lo=mid+1;else hi=mid}
 const lines=[];
 for(let i=lo;i<schedule.length&&schedule[i].start<=at;i++)if(schedule[i].end>at)lines.push(schedule[i].text);
 show(lines.join("\n"));
 if(until!==null&&t>=until){until=null;video.pause()}
}
let lastFrame=-Infinity,clockMisses=0,lastPresented=-1;
function resetFrameClock(){
 transportId++;clockMisses=0;lastFrame=-Infinity;lastPresented=-1;
}
function watchVideo(){
 if(!video.requestVideoFrameCallback)return;
 const token=transportId;
 video.requestVideoFrameCallback((now,metadata)=>{
   if(token===transportId&&!manual&&!video.paused&&!video.seeking&&video.readyState>=2){
     const {mediaTime,expectedDisplayTime,presentedFrames}=metadata;
     // Stalled, duplicate and out-of-order callbacks do not establish clock drift.
     // Fall back to the media element, never an extrapolated wall clock.
     const age=Math.max(now,performance.now())-expectedDisplayTime;
     const duplicate=Number.isFinite(presentedFrames)&&presentedFrames<=lastPresented;
     if(!Number.isFinite(mediaTime)||duplicate||age>Math.min(150,200/video.playbackRate)){
       lastFrame=-Infinity;paint();
     }else{
       if(Number.isFinite(presentedFrames))lastPresented=presentedFrames;
       lastFrame=now;
       clockMisses=Math.abs(video.currentTime-mediaTime)>.25?clockMisses+1:0;
       if(clockMisses>=2){
         video.pause();original();status("Playback clock changed · Original restored");clockMisses=0
       }else paint(clockMisses?video.currentTime:mediaTime)
     }
   }
   watchVideo()
 })
}
watchVideo();
function tick(now){
 // A time update is still needed for audio-only media, paused seeks and the manual clock.
 if(manual||video.paused||video.seeking||now-lastFrame>85)paint();
 requestAnimationFrame(tick)
}
tick();
function editionMismatch(){return !!project?.marks.length&&editionAtApproval!==$("edition").value.trim()}
function profile(){
 const custom=mode()==="custom";
 return {cps:custom?Number($("cps").value):17,minimum_ms:custom?Math.round(1000*Number($("min").value)):1000,rate:Math.round(1000*video.playbackRate)}
}
function original(){
 revision++;until=null;$("offset").value=0;
 document.querySelector("[value=original]").checked=true;$("limits").hidden=true;
 use(track?.cues||[]);status("Original")
}
async function refresh(){
 const id=++revision;
 $("limits").hidden=mode()!=="custom";
 if(!track||mode()==="original"||protectedTrack()||editionMismatch()){use(track?.cues||[]);status("Original");return}
 // Keep the current validated display until its successor is ready.
 // Do not flash the source while revalidating an approved schedule.
 if(until!==null){until=null;video.pause()}
 const result=await engine({source,project:{...project,profile:profile()},export:false,preview:true});
 if(id!==revision)return;
 if(result.error){original();status("Original · check reading limits");return}
 use(result.spans);status(result.skipped?"Reading limits active":project.marks.length?"Approved edits":"Original · no approved edits")
}
function blank(){
 $("checkpoint").checked=false;updateCheckpointStatus();
 resetCorrections();
 clearDialogue(true);resetDetection();clearEvidence();hints=[];projectRequest++;transportId++;
 generation++;reviewId++;editionAtApproval=null;track=null;project=null;source="";history=[];redo=[];
 $("trackState").textContent="Choose or drop an SRT or WebVTT file here.";
 original();renderList();if(editing)scanDialogue(false);
}
function picker(button,input,fn){
 $(button).onclick=()=>$(input).click();
 $(input).onchange=async e=>{
  const f=e.target.files[0];e.target.value="";
  if(f)try{await fn(f)}catch{status("Unable to open file · check the format")}
 }
}
picker("choose","media",f=>{
 if(video.src||manual)blank();resetDetection();identifyMedia(f);
 if(video.src)URL.revokeObjectURL(video.src);
 manual=running=false;$("companion").textContent="Use manual clock";video.hidden=false;
 $("cover").hidden=true;video.src=URL.createObjectURL(f);video.load();status("Preparing");
});
$("change").onclick=()=>$("media").click();
video.onloadedmetadata=()=>{video.playbackRate=Number($("speed").value);$("earlier").disabled=$("later").disabled=false;status("Ready")};
function jump(delta){
 until=null;transportId++;
 if(manual){position=Math.max(0,time()+delta);origin=performance.now();paint()}
 else if(video.readyState&&Number.isFinite(video.duration)){
   show("");video.currentTime=Math.max(0,Math.min(video.duration,video.currentTime+delta))
 }
}
$("earlier").onclick=()=>jump(-5);
$("later").onclick=()=>jump(5);
function directional(e){
 if(e.defaultPrevented||e.altKey||e.ctrlKey||e.metaKey||e.shiftKey)return;
 if(e.key!=="ArrowLeft"&&e.key!=="ArrowRight")return;
 e.preventDefault();jump(e.key==="ArrowLeft"?-5:5)
}
$("seekControls").onkeydown=directional;
document.addEventListener("keydown",e=>{
 if(document.activeElement===video&&e.composedPath()[0]===video&&["ArrowLeft","ArrowRight"].includes(e.key)){
   directional(e);
   if(e.defaultPrevented)e.stopPropagation()
 }
},true);
video.onseeking=()=>{resetFrameClock();show("")};video.onseeked=()=>paint();
video.onpause=()=>{resetFrameClock();if(!manual)paint()};
video.addEventListener("emptied",()=>{resetFrameClock();show("")});
video.addEventListener("enterpictureinpicture",()=>{video.pause();original();status("Use the local player for external captions")});
video.onerror=()=>{show("");status("Video unavailable · try another local format")};
video.onratechange=()=>{resetFrameClock();resetDetection();refresh();review();updateScriptReview()};
document.addEventListener("visibilitychange",()=>{if(document.hidden){video.pause();if(running)$("companion").click()}else paint()});
$("full").onclick=()=>document.fullscreenElement?document.exitFullscreen():$("stage").requestFullscreen().catch(()=>status("Full screen unavailable"));
$("speed").onchange=()=>video.playbackRate=Number($("speed").value);
$("companion").onclick=()=>{
 $("earlier").disabled=$("later").disabled=false;
 if(!manual){video.pause();manual=true;position=0;video.hidden=true;$("cover").hidden=true}
 position=time();running=!running;origin=performance.now();
 $("companion").textContent=running?"Pause manual clock":"Resume manual clock";status("Companion · manual clock")
};
async function openTrack(file){
 if(file.size>8388608){status("Track exceeds 8 MiB");return}
 const g=++generation;status("Preparing");
 const raw=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(await file.arrayBuffer());
 if(g!==generation)return;
 const r=await engine({source:raw,export:false});
 if(g!==generation)return;
 if(r.error){status("Track unavailable · "+r.error);return}
 blank();
 containsTelugu=/[\u0C00-\u0C7F]/u.test(raw);
 track=r.track;hints=r.hints;source=raw;project=r.project;name=file.name.replace(/\.(srt|vtt)$/i,"");
 $("trackState").textContent=(track.vtt?"WebVTT":"SRT")+" · "+track.cues.length+" cues · Original"+(containsTelugu?" · Telugu detected · timing protected":"");
 original();renderList();if(editing)scanDialogue(false);
}
picker("subtitle","track",openTrack);
// The editor has no network endpoints. Only mount the separate lookup page
// on demand. The child can return one track, never playback or timing edits.
const catalog=$("catalog");
let finderFrame=null;
function closeCatalog(){
 finderFrame?.remove();
 finderFrame=null;
 if(catalog.open)catalog.close()
}
$("closeCatalog").onclick=closeCatalog;
catalog.oncancel=closeCatalog;
addEventListener("pagehide",closeCatalog);
$("findOnline").onclick=()=>{
 if(finderFrame)return;
 const frame=document.createElement("iframe");
 frame.title="Online subtitle sources";
 frame.referrerPolicy="no-referrer";
 frame.src="companion.html?finder";
 finderFrame=frame;
 $("catalogFrame").replaceChildren(frame);
 catalog.showModal()
};
addEventListener("message",async e=>{
 if(!finderFrame||e.source!==finderFrame.contentWindow||!catalog.open)return;
 if(location.protocol!=="file:"&&e.origin!==location.origin)return;
 const msg=e.data;
 if(msg?.kind==="close_lookup"){closeCatalog();return}
 if(msg?.kind!=="subtitle_import"||typeof msg.text!=="string"||!msg.text||msg.text.length>8388608)return;
 if(track&&!confirm("Replace this track and its unsaved timing decisions?"))return;
 const file=new File([msg.text],msg.vtt?"catalog.vtt":"catalog.srt",{type:"text/plain"});
 closeCatalog();
 if([...$("written").options].some(option=>option.value===msg.language))$("written").value=msg.language;
 try{await openTrack(file)}catch{status("Track unavailable · try another source")}
});
document.ondragover=e=>e.preventDefault();
document.ondrop=e=>{e.preventDefault();const f=e.dataTransfer.files[0];if(f)openTrack(f).catch(()=>status("Check encoding · UTF-8 required"))};
$("restore").onclick=original;
document.addEventListener("keydown",e=>{if(e.altKey&&e.code==="KeyO"){e.preventDefault();original()}});
for(const el of document.querySelectorAll("[name=mode], #cps, #min, #forced, #spoken, #written"))el.onchange=()=>{resetDetection();refresh();review();updateScriptReview();if(editing)scanDialogue(false)};
$("edition").oninput=()=>{resetDetection();clearEvidence();if(project&&project.marks.length){original();status("Confirm edition before export")}review()};
$("size").oninput=()=>{$("sizeText").value=$("size").value+" px";$("captions").style.setProperty("--cap",$("sizeText").value.replace(" ",""))};
$("back").onchange=()=>$("captions").className=$("back").value;
$("clear").onclick=()=>{if(video.src)URL.revokeObjectURL(video.src);worker?.terminate();forgetTiming();location.reload()};
function switchMode(on){
 if(!on){clearDialogue(true);projectRequest++;resetDetection();clearEvidence();$("mark").value="";$("wave").hidden=true;hideDraft()}
 editing=on;$("desk").hidden=!on;$("view").setAttribute("aria-pressed",!on);
 $("edit").setAttribute("aria-pressed",on);$("heading").textContent=on?"Timing editor":"Screening room";
 renderList();if(on)scanDialogue(false);showWave();if(!on){batchToken++;batch=[];$("jobs").replaceChildren();$("batchSummary").textContent=""}if(on){$("desk").scrollIntoView({block:"nearest"});list.focus()}else{$("view").focus();if(until!==null){video.pause();until=null}refresh()}
}
$("view").onclick=()=>switchMode(false);
$("edit").onclick=()=>{if(!editing){$("warning").returnValue="";$("warning").showModal()}};
$("warning").onclose=()=>{if($("warning").returnValue==="ok")switchMode(true)};
function renderList(){
 reviewId++;list.replaceChildren();$("word").replaceChildren();
 for(const id of ["dialogue","scriptReview","segments","sourceTime","reason","filePlan","hints","regions"])$(id).replaceChildren();
 $("inspector").hidden=!track;$("save").disabled=$("load").disabled=$("export").disabled=$("audit").disabled=!track;
 $("undo").disabled=!history.length;$("redo").disabled=!redo.length;
 if(!editing||!track)return;
 const options=document.createDocumentFragment();
 for(const c of track.cues)options.append(new Option(c.id+"   "+c.text,c.id));
 list.append(options);list.selectedIndex=0;$("filePlan").textContent="Download a separate copy · "+outputName();
 selectCue()
}
function outputName(){return name+".nospoil."+($("written").value)+"."+(track.vtt?"vtt":"srt")}
function updateScriptReview(){
 const c=cue();
 $("scriptReview").textContent=editing&&c&&!$("forced").checked?reviewScripts(c,track.cues.slice(Math.max(0,c.id-9),c.id-1)):"";
}
function selectCue(){
 const c=cue();if(!c)return;
 showDraft(c);showSuggestion();
 $("dialogue").textContent=c.text;
 showDialogue();
 updateScriptReview();
 $("sourceTime").textContent=seconds(c.start)+" – "+seconds(c.end)+" s · Manual timing";
 const mark=project.marks.find(m=>m.id===c.id);
 const words=c.text.trim().split(/\s+/);
 $("word").replaceChildren(...words.slice(1).map((w,i)=>new Option((i+2)+" · "+w,i+1)));
 $("word").value=mark?.word??Math.max(1,words.length-2);
 $("mark").value=mark?seconds(mark.at):"";
 review()
}
list.onchange=selectCue;
function clearEvidence(){
 evidenceRequest++;evidence=null;
 $("hints").replaceChildren();$("regions").replaceChildren()
}
picker("wordFile","evidence",async f=>{
 clearEvidence();
 if(!editing||!track||f.size>2097152){status("Use a timing file up to 2 MiB");return}
 const n=evidenceRequest,edition=$("edition").value.trim();
 const input=JSON.parse(await f.text());
 if(n!==evidenceRequest)return;
 const result=await engine({source,evidence:input,edition,export:false});
 if(n!==evidenceRequest||!editing)return;
 if(!result.review_only){status("Timing evidence unavailable · "+(result.error||"invalid file"));return}
 evidence=result;review()
});
function describeEvidence(c){
 if(protectedTrack()||c.protected){$("hints").textContent="Protected · keep source";$("regions").textContent="";return}
 const hint=hints[c.id-1],i=Number($("word").value);
 const match=evidence?.matches[c.id]?.[i-1];
 const context=hint?.word?"Possible answer at word "+(hint.word+1)+" · uncalibrated":(hint?.reason||"unknown context").replaceAll("_"," ");
 const range=match?.low!=null?"Matched onset "+seconds(match.low)+"–"+seconds(match.high)+" s · check both ends by ear":(match?.reason||"no verified onset").replaceAll("_"," ");
 $("hints").textContent=context+" · "+range;
 const parts=evidence?.regions||[];
 $("regions").textContent=parts.slice(0,10).map(p=>seconds(p.first)+"–"+seconds(p.last)+" s · "+p.reason.replaceAll("_"," ")+" · "+(p.median_offset==null?"need more anchors":Math.round(p.median_offset/1000)+" ms")).join(" / ")+(parts.length>10?" · see CLI for all regions":"")
}
function candidate(){
 const id=cue().id;
 return {...project,profile:profile(),marks:[...project.marks.filter(m=>m.id!==id),{id,word:Number($("word").value),at:Math.round(Number($("mark").value)*1e6)}]}
}
async function review(){
 showWave();const n=++reviewId,c=cue();if(!editing||!c)return;
 describeEvidence(c);
 const locked=project.locks.includes(c.id);
 $("filePlan").textContent="Download a separate copy · "+outputName();
 $("lock").textContent=locked?"Unlock":"Lock";$("reject").disabled=locked;
 $("approve").disabled=true;$("compare").disabled=true;
 const why=$("reason");$("segments").replaceChildren();
 const issue=editionMismatch()?"Restore the matching edition or remove edits":protectedTrack()?"Protected track or language":c.protected||(!$("mark").value?"Set a manual time or use the playhead.":null);
 if(issue){why.textContent=issue;return}
 const r=await engine({source,project:candidate(),export:false});
 if(n!==reviewId)return;
 if(r.error){why.textContent="Keep source · "+r.error;return}
 const fragments=r.spans.filter(s=>s.id===c.id);
 for(const s of fragments){
  const el=document.createElement("span");
  const cps=Array.from(s.text).length*1e6*video.playbackRate/(s.end-s.start);
  el.textContent=seconds(s.start)+" s · "+cps.toFixed(1)+" chars/s";el.style.flex=String(s.end-s.start);
  $("segments").append(el)
 }
 why.textContent=locked?"Locked":"Reading checks passed · confirm the phrase and spoken onset.";
 $("approve").disabled=locked;$("compare").disabled=manual||!video.src;
}
let queuedReview;
for(const id of ["word","mark"])$(id).oninput=()=>{
 reviewId++;
 $("approve").disabled=$("compare").disabled=true;
 clearTimeout(queuedReview);
 queuedReview=setTimeout(review,75)
};
$("now").onclick=()=>{$("mark").value=time().toFixed(3);review()};
function change(next,record=true){
 projectRequest++;
 if(record){history.push(project);history=history.slice(-100);redo=[]}
 if(next.marks.length&&!project.marks.length&&record)editionAtApproval=$("edition").value.trim();project=next;$("undo").disabled=!history.length;$("redo").disabled=!redo.length;
 selectCue();refresh();writeCheckpoint()
}
$("approve").onclick=()=>{change(candidate());status("Split approved")};
$("reject").onclick=()=>change({...project,marks:project.marks.filter(m=>m.id!==cue().id)});
$("lock").onclick=()=>{const id=cue().id;change({...project,locks:project.locks.includes(id)?project.locks.filter(x=>x!==id):[...project.locks,id]})};
$("undo").onclick=()=>{if(history.length){redo.push(project);change(history.pop(),false)}};
$("redo").onclick=()=>{if(redo.length){history.push(project);change(redo.pop(),false)}};
let variant=false;
$("compare").onclick=async()=>{
 const c=cue(),n=reviewId,id=++revision,transport=transportId;
 const r=await engine({source,project:candidate(),export:false});
 if(n!==reviewId||id!==revision||r.error||transport!==transportId||!editing)return;
 variant=!variant;use(variant?track.cues:r.spans);
 status(variant?"A · Original":"B · Proposal");
 video.currentTime=Math.max(0,c.start/1e6-2);until=c.end/1e6+2;
 video.play().catch(()=>status("Press play to compare"));
};
function download(file,text){
 const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([text],{type:"application/octet-stream"}));
 a.download=file;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)
}
function snapshot(){
 return {...project,profile:profile(),media_id:mediaId,edition:$("edition").value.trim(),language:$("written").value,spoken:$("spoken").value,forced:$("forced").checked}
}
$("save").onclick=()=>{
 if(mediaFile&&!mediaId){status("Wait for video identification");return}
 if(editionMismatch()){status("Edition mismatch");return}
 if(protectedTrack()&&project.marks.length){status("Restore the approved language and track first");return}
 download(name+".nospoil.json",JSON.stringify({...snapshot(),history,redo}))
};
picker("load","project",loadProject);
async function loadProject(file){
 if(!track||file.size>8388608)return;
 const g=generation,request=++projectRequest;
 const {history:h=[],redo:r=[],...p}=JSON.parse(await file.text());
 if(g!==generation||!editing||request!==projectRequest)return;
 if(!Array.isArray(h)||!Array.isArray(r)||h.length+r.length>100||[p,...h,...r].some(x=>!x||x.digest!==track.digest||x.version!==1||!Array.isArray(x.locks)||!Array.isArray(x.marks)||x.marks.some(m=>!m||![m.id,m.at,m.word].every(Number.isSafeInteger))||x.locks.some(id=>!Number.isSafeInteger(id)))){status("Stale or unsupported project");return}
 if((p.media_id&&p.media_id!==mediaId)||p.edition!==$("edition").value.trim()||p.language!==$("written").value||(p.spoken&&p.spoken!==$("spoken").value)){status("Confirm matching edition and languages");return}
 const result=await engine({source,project:p,export:false});
 if(g!==generation||!editing||request!==projectRequest)return;
 if(p.edition!==$("edition").value.trim()||p.language!==$("written").value||p.spoken&&p.spoken!==$("spoken").value){status("Confirm matching edition and languages");return}
 if(result.error||!p.profile){status(result.error||"Missing profile");return}
 editionAtApproval=p.edition;history=h;redo=r;$("forced").checked=Boolean(p.forced)||$("forced").checked;
 resetDetection();$("cps").value=p.profile.cps;$("min").value=p.profile.minimum_ms/1000;original();change(p,false);
}
const recoveryKey="nospoil-timing-v1";
function updateCheckpointStatus(){
 try{
  const saved=sessionStorage.getItem(recoveryKey)!==null;
  $("recover").disabled=$("forget").disabled=!saved;
  $("recoveryState").textContent=saved?"Timing copy available in this tab":"No timing copy in this tab"
 }catch{$("recoveryState").textContent="Storage unavailable · save a project instead";$("checkpoint").disabled=$("recover").disabled=$("forget").disabled=true}
}
function forgetTiming(){
 $("checkpoint").checked=false;
 try{sessionStorage.removeItem(recoveryKey)}catch{status("Clear browser storage manually")}
 updateCheckpointStatus()
}
function writeCheckpoint(){
 if(!$("checkpoint").checked)return;
 if(!project||editionMismatch()||(mediaFile&&!mediaId)||protectedTrack()&&project.marks.length){
  $("checkpoint").checked=false;$("recoveryState").textContent="No change saved · check media and language";return
 }
 try{
  // Persist only decisions and binding fields. Never serialize untrusted project extras.
  const clean=p=>({version:1,digest:track.digest,edition:$("edition").value.trim(),language:$("written").value,
   spoken:$("spoken").value,forced:$("forced").checked,media_id:mediaId,profile:profile(),locks:p.locks,
   marks:p.marks.map(({id,word,at})=>({id,word,at}))});
  sessionStorage.setItem(recoveryKey,JSON.stringify({...clean(project),history:history.map(clean),redo:redo.map(clean)}));
  updateCheckpointStatus()
 }catch{$("checkpoint").checked=false;$("recoveryState").textContent="Could not save timing · save a project instead"}
}
$("checkpoint").onchange=()=>{if($("checkpoint").checked)writeCheckpoint();else forgetTiming()};
$("forget").onclick=forgetTiming;
$("recover").onclick=async()=>{
 if(!editing||!track){status("Open the matching track first");return}
 try{
  const saved=sessionStorage.getItem(recoveryKey);
  if(!saved)return;
  const p=JSON.parse(saved);
  if((p.media_id||null)!==(mediaId||null)||mediaFile&&!mediaId){status("Open the matching video first");return}
  await loadProject(new Blob([saved]))
 }catch{status("Recovery unavailable · open a saved project")}
};
updateCheckpointStatus();
async function prepareExport(audit){
 const p=snapshot(),g=generation,version=projectRequest;
 if(editionMismatch()){status("Edition mismatch");return}
 if(protectedTrack()&&p.marks.length){status("Protected · remove edits first");return}
 const r=await engine({source,project:p,export:true,audit});
 if(g!==generation||!editing||version!==projectRequest||JSON.stringify(p)!==JSON.stringify(snapshot())){status("Changed during export · retry");return}
 if(r.error){status("Export stopped · "+r.error);return}
 if(audit)download(name+".changes.json",JSON.stringify(r.report,null,2));
 else download(outputName(),r.file);
 status(audit?"Report prepared":"Copy prepared")
};
$("export").onclick=()=>prepareExport(false);
$("audit").onclick=()=>prepareExport(true);
