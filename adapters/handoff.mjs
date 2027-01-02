// Optional, owner-installed caption handoff. No subtitle data crosses this boundary.
// Keep the restoration timer in the page so it survives extension termination.
export function allowCaptionHandoff(video,allowed){
 if(!(video instanceof HTMLVideoElement)||typeof allowed!=="function")throw TypeError();
 if(video.hasAttribute("data-nosp-handoff"))throw Error("Already installed");
 const tracks=video.textTracks,events=["seeking","emptied","ended","encrypted","enterpictureinpicture","error"];
 let original=null,timer=0,src="";
 const showing=()=>Array.from(tracks).filter(t=>["subtitles","captions"].includes(t.kind)&&t.mode==="showing");
 function restore(){
  clearTimeout(timer);
  const prior=original;original=null;
  if(prior&&prior.mode==="hidden"&&Array.from(tracks).includes(prior)&&!showing().length)prior.mode="showing"
 }
 function valid(){
  return video.isConnected&&!document.hidden&&!video.mediaKeys&&!video.seeking&&!video.ended&&
   document.pictureInPictureElement!==video&&document.fullscreenElement!==video&&!!video.currentSrc&&allowed()===true
 }
 function request(event){
  if(!event.cancelable||(event.type==="nosp:renew")!==!!original)return;
  try{
   if(!valid()||(original&&src!==video.currentSrc)){restore();return}
   if(!original){
    const active=showing();
    if(active.length!==1||active[0].kind!=="subtitles"||!active[0].cues?.length)return;
    src=video.currentSrc;original=active[0];original.mode="hidden"
   }
   if(original.mode!=="hidden"||showing().length){restore();return}
   clearTimeout(timer);timer=setTimeout(restore,850);event.preventDefault()
  }catch{restore()}
 }
 function check(){
  if(!original)return;
  try{if(!valid()||original.mode!=="hidden"||showing().length)restore()}catch{restore()}
 }
 const cancel=e=>{if(e.altKey&&e.key.toLowerCase()==="o")restore()};
 video.setAttribute("data-nosp-handoff","1");
 video.addEventListener("nosp:replace",request);
 video.addEventListener("nosp:renew",request);
 video.addEventListener("nosp:restore",restore);
 for(const event of events)video.addEventListener(event,restore);
 tracks.addEventListener("change",check);
 document.addEventListener("visibilitychange",check);
 document.addEventListener("fullscreenchange",check);
 window.addEventListener("pagehide",restore);
 window.addEventListener("keydown",cancel,true);
 return ()=>{
  restore();video.removeAttribute("data-nosp-handoff");
  video.removeEventListener("nosp:replace",request);
  video.removeEventListener("nosp:renew",request);
  video.removeEventListener("nosp:restore",restore);
  for(const event of events)video.removeEventListener(event,restore);
  tracks.removeEventListener("change",check);
  document.removeEventListener("visibilitychange",check);
  document.removeEventListener("fullscreenchange",check);
  window.removeEventListener("pagehide",restore);
  window.removeEventListener("keydown",cancel,true)
 }
}
