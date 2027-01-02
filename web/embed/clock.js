"use strict";
// Only this separate origin loads the official player API. No caption data enters this frame.
const id=location.hash.slice(1), viewer=document.body.dataset.viewer;
let player,timer,closed=false;
function send(state,at=0,duration=0,rate=1){
 if(!closed)parent.postMessage({id,state,at,duration,rate},viewer);
}
function fail(){
 send("error");closed=true;clearInterval(timer);
}
function sample(){
 try{
  const state=player.getPlayerState();
  if(![1,2].includes(state)){send(state===0?"ended":"waiting");return}
  const current=new URL(player.getVideoUrl());
  if(current.origin!=="https://www.youtube.com"||current.searchParams.get("v")!==id){fail();return}
  send(state===1?"playing":"paused",player.getCurrentTime(),player.getDuration(),player.getPlaybackRate?.()??1)
 }catch{fail()}
}
window.onYouTubeIframeAPIReady=()=>{
 if(closed)return;
 player=new YT.Player("video",{width:"100%",height:"100%",videoId:id,playerVars:{origin:location.origin,playsinline:1},
  events:{onReady:()=>{if(!closed){sample();timer=setInterval(sample,80)}},onStateChange:sample,onPlaybackRateChange:sample,onError:fail}})
};
if(/^[A-Za-z0-9_-]{11}$/.test(id)){
 const api=document.createElement("script");
 api.src="https://www.youtube.com/iframe_api";api.onerror=fail;document.head.append(api)
}else fail();
addEventListener("pagehide",()=>{closed=true;clearInterval(timer)});
