"use strict";
(()=>{
 const $=id=>document.getElementById(id);
 const video=$("video"),player=$("player"),approve=$("approve");
 const say=value=>$("status").textContent=value;
 let media="",epoch=0,track=null,controls=null,scan=null,worker=null,timeout;
 function release(){
  controls?.destroy();controls=null;approve.checked=false
 }
 function stopWorker(){
  worker?.terminate();worker=null;clearTimeout(timeout)
 }
 function reset(){
  epoch++;release();stopWorker();scan?.cancel();scan=null;
  track=null;approve.disabled=true
 }
 function clear(keepFile=false){
  reset();
  if(media){video.pause();video.removeAttribute("src");video.load();URL.revokeObjectURL(media)}
  media="";if(!keepFile)$("media").value="";$("file").value="";
  $("seek").value=0;$("file").disabled=$("play").disabled=$("seek").disabled=true;
  $("time").textContent="0:00";$("empty").hidden=false;preferences(false);
  say("Video and captions stay on this device.")
 }
 $("clear").onclick=()=>clear();
 $("media").onchange=()=>{
  const file=$("media").files[0];
  if(!file)return;
  clear(true);
  media=URL.createObjectURL(file);video.src=media;
  say("Opening video…")
 };
 video.onloadedmetadata=()=>{
  if(video.currentSrc!==media)return;
  if(!Number.isFinite(video.duration)||video.duration<=0||!video.videoWidth){
   clear();say("Choose a supported video with a known duration.");return
  }
  $("seek").max=String(video.duration);$("seek").disabled=$("play").disabled=$("file").disabled=false;
  video.ontimeupdate();$("empty").hidden=true;say("Choose a matching UTF-8 SRT or WebVTT file.")
 };
 video.onerror=()=>{if(media){clear();say("Video unavailable. Check the format.")}};
 const stamp=t=>Math.floor(t/60)+":"+String(Math.floor(t)%60).padStart(2,"0");
 video.ontimeupdate=()=>{
  if(!media)return;
  $("seek").value=String(video.currentTime);
  $("time").textContent=stamp(video.currentTime)+" / "+stamp(video.duration)
 };
 $("seek").oninput=()=>{video.currentTime=Number($("seek").value)};
 $("play").onclick=async()=>{
  try{if(video.paused)await video.play();else video.pause()}catch{say("Playback unavailable. Check the video format.")}
 };
 video.onplay=video.onpause=()=>{
  const label=video.paused?"Play":"Pause";
  $("play").title=label;$("play").setAttribute("aria-label",label);
  $("playPath").setAttribute("d",video.paused?"M7 4v16l13-8Z":"M6 5h4v14H6ZM14 5h4v14h-4Z")
 };
 function preferences(open){
  $("preferences").hidden=!open;$("gear")?.setAttribute("aria-expanded",String(open))
 }
 $("gear").onclick=()=>preferences($("preferences").hidden);
 player.onkeydown=e=>{
  if(e.key==="Escape"&&!$("preferences").hidden){preferences(false);$("gear")?.focus()}
 };
 $("size").onchange=()=>player.style.setProperty("--nosp-font-size",$("size").value+"px");
 $("volume").oninput=()=>video.volume=Number($("volume").value);
 $("full").onclick=async()=>{
  try{if(document.fullscreenElement)await document.exitFullscreen();else await player.requestFullscreen()}
  catch{say("Fullscreen is unavailable.")}
 };
 $("file").onchange=async()=>{
  const file=$("file").files[0];
  reset();const key=epoch;
  if(!file||!media)return;
  const fail=()=>{if(key===epoch){reset();say("Check the file format, encoding and edition.")}};
  if(file.size>8388608){fail();return}
  say("Checking the track locally…");
  try{
   const source=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(await file.arrayBuffer());
   if(key!==epoch)return;
   const url=URL.createObjectURL(new Blob([workerCode],{type:"text/javascript"}));
   try{worker=new Worker(url)}finally{URL.revokeObjectURL(url)}
   timeout=setTimeout(fail,15000);
   worker.onerror=fail;
   worker.onmessage=({data})=>{
    if(key!==epoch)return;
    stopWorker();
    const spans=data?.result?.track?.cues;
    if(!spans?.length||spans.some(c=>c.end>video.duration*1e6)){fail();return}
    const ready=result=>{
     if(key!==epoch)return;
     track={mediaId:media,spans,rate:1,reviewed:false};approve.disabled=false;
     say(spans.length+" cues. "+(result?"Local check complete.":"Check interrupted.")+" Confirm edition and timing.")
    };
    scan=dialogueReview.scan([spans,"","mixed"],source,()=>ready(true),()=>ready(false))
   };
   worker.postMessage({id:1,request:{source,export:false}})
  }catch{fail()}
 };
 approve.onchange=()=>{
  if(!approve.checked){release();say("NoSpoil off. Original tracks unchanged.");return}
  try{
   controls=NoSpoil.mountSettings({host:"owned-html",player,video,settings:$("gear"),
    track:{...track,reviewed:true},mediaId:()=>media,allowed:()=>approve.checked});
   say("Use the subtitle button beside Settings. Player captions take priority.")
  }catch{release();say("Player state changed. Check the edition and playback speed.")}
 };
 for(const event of ["ended","ratechange"])video.addEventListener(event,()=>{
  if(controls){release();say("Playback changed. Check the track again before enabling.")}
 });
 addEventListener("pagehide",()=>clear())
})();
