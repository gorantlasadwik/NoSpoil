// V1 adapter contract. Default deny access. Never owns host tracks.
export const version=1
export const policies=Object.freeze({
  netflix:"No approved interface. Site interaction is disabled.",
  jiohotstar:"India playback permissions are unresolved. Site interaction is disabled.",
  primevideo:"No approved territorial caption API. Site interaction is disabled.",
  youtube:"Creator files only. No caption download, publication or player overlay."
})
export function capabilities(host){
  const own=host==="owned-html"
  return Object.freeze({version,id:host,level:own?2:0,basis:own?"authorised local file":"none",
    source:own?"user file":null,precisionUs:null,leadUs:null,nativeControl:false,
    events:own?["seek","rate","pause","ended","time","error"]:[],rollback:"clear separate output",
    fullscreen:false,pip:false,network:false,reason:policies[host]||"No site integration"})
}
export function session(host,display){
  const caps=capabilities(host)
  let state=null,generation=0
  function detach(){
    if(!state)return
    state=null;generation++;display([])
  }
  function attach(id,spans){
    if(!caps.level||!id)throw Error("permission_denied")
    if(state?.id===id&&state?.spans===spans)return generation
    detach()
    if(!Array.isArray(spans)||spans.length>100000||spans.some((s,i)=>!Number.isSafeInteger(s.start)||!Number.isSafeInteger(s.end)||s.start<0||s.end<=s.start||typeof s.text!=="string"||(i&&s.start<spans[i-1].start)))throw Error("bad_input")
    const snapshot=spans.map(({start,end,text})=>({start,end,text}))
    let end=0
    const prefix=snapshot.map(s=>end=Math.max(end,s.end))
    state={id,spans,snapshot,prefix,misses:0}
    return ++generation
  }
  function observe(gen,us,delta=0){
    if(gen!==generation||!state)return false
    if(!Number.isSafeInteger(us)||!Number.isFinite(delta)){detach();return false}
    state.misses=Math.abs(delta)>250000?state.misses+1:0
    if(state.misses>=2){detach();return false}
    let lo=0,hi=state.prefix.length
    while(lo<hi){
      const mid=(lo+hi)>>1
      if(state.prefix[mid]<=us)lo=mid+1
      else hi=mid
    }
    const active=[]
    for(let i=lo;i<state.snapshot.length&&state.snapshot[i].start<=us;i++){
      const s=state.snapshot[i]
      if(us<s.end)active.push(s.text)
    }
    display(active)
    return true
  }
  function seek(){
    if(state){state.misses=0;display([]);generation++}
    return generation
  }
  return {attach,detach,observe,seek,caps}
}
const activePlayers=new WeakMap()
export function companion(video,output,mediaId,spans){
  activePlayers.get(video)?.()
  const visible=()=>Array.from(video.textTracks).some(t=>t.mode==="showing"&&["captions","subtitles"].includes(t.kind))
  if(!video.currentSrc||video.readyState<1||visible()||document.pictureInPictureElement||document.fullscreenElement)throw Error("unsupported_feature")
  const client=session("owned-html",lines=>{
    const text=lines.join("\n")
    if(output.textContent!==text)output.textContent=text
  })
  let g=client.attach(mediaId,spans),frame=0
  const abort=new AbortController(),options={signal:abort.signal}
  const identity=video.currentSrc
  activePlayers.set(video,stop)
  function stop(){
    if(abort.signal.aborted)return
    activePlayers.delete(video)
    abort.abort()
    if(frame)video.cancelVideoFrameCallback(frame)
    client.detach()
  }
  function paint(){
    if(video.currentSrc!==identity||visible()){stop();return}
    if(!video.seeking)client.observe(g,Math.round(video.currentTime*1e6))
  }
  function next(){
    const token=g
    frame=video.requestVideoFrameCallback((_,meta)=>{
      if(abort.signal.aborted)return
      if(video.currentSrc!==identity||visible()){stop();return}
      if(!video.seeking&&token===g&&!video.paused){
        const diff=Math.round((video.currentTime-meta.mediaTime)*1e6)
        if(!client.observe(token,Math.round(meta.mediaTime*1e6),diff)){stop();return}
      }
      next()
    })
  }
  video.addEventListener("seeking",()=>{g=client.seek()},options)
  for(const event of ["pause","seeked"])video.addEventListener(event,paint,options)
  if(!video.requestVideoFrameCallback)video.addEventListener("timeupdate",paint,options)
  // A new speed needs a freshly validated reading profile.
  video.addEventListener("ratechange",stop,options)
  video.textTracks.addEventListener("change",paint,options)
  document.addEventListener("fullscreenchange",stop,options)
  document.addEventListener("visibilitychange",()=>{if(document.hidden)stop()},options)
  window.addEventListener("pagehide",stop,options)
  for(const event of ["emptied","ended","error","enterpictureinpicture"])video.addEventListener(event,stop,options)
  if(video.requestVideoFrameCallback)next()
  paint()
  return stop
}


// A separate scheduler for an authorised, dynamic owner-provided stream.
// The caller retains Original. No native track is hidden or altered.
export function lookAhead(host) {
  if(!capabilities(host).level)throw Error("permission_denied")
  const horizon=2000000, margin=250000, limit=128
  let queue=[],epoch=0,position=0,misses=0,suspended=true
  const valid=t=>Number.isSafeInteger(t)&&t>=0
  function reset(now){
    suspend()
    if(!valid(now))throw Error("bad_clock")
    suspended=false;position=now;misses=0
    return epoch
  }
  function suspend(){queue=[];suspended=true;epoch++}
  function observe(token,now,delta=0){
    if(suspended||token!==epoch)return false
    if(!valid(now)||now<position||!Number.isSafeInteger(delta)){suspend();return false}
    misses=Math.abs(delta)>margin?misses+1:0
    if(misses>=2){suspend();return false}
    position=now;queue=queue.filter(s=>s.end>position)
    return true
  }
  function offer(token,span){
    if(suspended||token!==epoch)return "stale"
    if(!span||!valid(span.start)||!valid(span.end)||span.start>=span.end||
      typeof span.text!=="string"||!span.text.trim()||span.text.length>4096)return "invalid"
    const lead=span.start-position
    if(lead<margin)return "keep_original"
    if(lead>horizon)return "later"
    if(queue.length>=limit)return "full"
    if(queue.some(s=>s.start<span.end&&span.start<s.end))return "overlap"
    queue.push({start:span.start,end:span.end,text:span.text})
    return "queued"
  }
  function active(token){
    if(suspended||token!==epoch)return null
    const found=queue.find(s=>s.start<=position&&position<s.end)
    return found?{...found}:null
  }
  return Object.freeze({reset,suspend,observe,offer,active})
}
