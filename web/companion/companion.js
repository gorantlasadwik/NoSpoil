"use strict";
const $=id=>document.getElementById(id), say=(id,text)=>$(id).textContent=text;
const fileGrants={archive:['https://*.archive.org/*'],nasa:['https://images-assets.nasa.gov/*'],blender:['https://durian.blender.org/*','https://download.blender.org/*']};
const tabId=Number(new URLSearchParams(location.search).get("tab"));
let network=new AbortController(),probeTime=0;
let generation=0,selection=0,loadId=0,clock=0,base=null,linked=false,visible=false,native=false,raw="",adjusted="",vtt=false,cues=[],prefix=[],duration=0;
const finder=new URLSearchParams(location.search).has("finder");
const broker=finder&&location.hostname==="127.0.0.1"&&document.documentElement.dataset.catalog;
const canGrant=Boolean(globalThis.chrome?.runtime?.getManifest?.().optional_host_permissions);
if(finder){
 say("pageTitle","Search by title");
 document.body.classList.add("finder");
 $("importActions").before($("trackSummary"));
 for(const el of document.querySelectorAll(".playerOnly,header"))el.hidden=true;
 $("lookupHelp").hidden=false;
 say("lookupHelp",broker==="keyed"?"Local catalog helper active. OpenSubtitles and SubSource requests use your keys and count toward provider quotas.":broker?"Local catalog helper active. Check the title and language before sharing.":canGrant?"Choose Load to grant a file host if needed. Keyed providers use the optional native helper.":"For the widest catalog access, open Online lookup.cmd from the desktop package with Python 3.13. Direct downloads depend on each catalog’s browser permissions.");
 if(broker!=="keyed"&&!canGrant)for(const name of ["opensubtitles","subsource"])$("source").querySelector('option[value="'+name+'"]').remove();
 $("sendTrack").hidden=false;
 say("log","Auto-fetch checks for an exact match. Verify the edition before importing.");
 $("sendTrack").onclick=()=>{
  if(!raw||parent===window)return;
  const text=adjusted||decodeTrack(raw,"").text;
  parent.postMessage({kind:"subtitle_import",text,vtt,language:$("language").value},"*")
 };
 addEventListener("keydown",e=>{
  if(e.key==="Escape")parent.postMessage({kind:"close_lookup"},"*")
 });
 addEventListener("pagehide",()=>network.abort())
}

// Pure title parser. Keep provider boilerplate, URLs and account data out of searches.
function movieTitle(value){
 if(typeof value!=="string"||value.length>300)return "";
 if(/ - YouTube$/iu.test(value))value=value.replace(/^\(\d+\)\s*/u,"").replace(/ - YouTube$/iu,"").split(/\s+\|\s+/u)[0];
 if(/[\u0000-\u001f\u007f\u202a-\u202e\u2066-\u2069@\\/<>{}=]|https?:|www\./iu.test(value))return "";
 let title=value.normalize("NFC").replace(/\s+/gu," ").trim();
 const service="(?:Airtel Xstream Play|Airtel Xstream|Xstream Play|Amazon Prime Video|Amazon MX Player|The Roku Channel|Disney\\+ Hotstar|Lionsgate Play|Prime Video|ManoramaMAX|Crunchyroll|Dailymotion|Jio Hotstar|JioHotstar|discovery\\+|Paramount\\+|Apple TV\\+|MX Player|JioCinema|aha Video|Pluto TV|Apple TV|Sony LIV|YouTube|Hotstar|Netflix|SonyLIV|Sun NXT|hoichoi|ETV Win|HBO Max|Peacock|Disney\\+|Twitch|SunNXT|ETVWin|Vimeo|Zee 5|ZEE5|Hulu|Tubi|MUBI|Plex|aha|Max)";
 title=title.replace(new RegExp("^"+service+"\\s*[:|–—-]\\s*","i"),"")
            .replace(new RegExp("\\s*(?:[|–—]|\\s-)\\s*"+service+"(?: india)?$","i"),"")
            .replace(/^watch\s+(?=.+\s+(?:full movie|online|on demand)\b)/i,"")
            .replace(/\s+(?:full movie|online|on demand)(?: in hd)?$/i,"").trim();
 title=title.replace(/^watch\s+(.+?)\s+(?:full movie|online|on demand)(?:\s+on\s+.{1,30})?$/iu,"$1")
            .replace(/\s+(?:full movie|online)(?: in hd)?$/i,"").trim();
 // Normalize only season/episode markers, leaving the actual series title intact.
 const digits=n=>n.replace(/[०-९౦-౯০-৯٠-٩۰-۹０-９]/gu,c=>String("०१२३४५६७८९౦౧౨౩౪౫౬౭౮౯০১২৩৪৫৬৭৮৯٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹０１２３４５６７８９".indexOf(c)%10));
 title=title.replace(/(?:season|సీజన్|सीज़न|सीजन|সিজন|temporada|saison|staffel|الموسم|시즌)\s*([0-9०-९౦-౯০-৯٠-٩۰-۹０-９]{1,3})\s*[,.:|–—-]?\s*(?:episode|ఎపిసోడ్|एपिसोड|পর্ব|episodio|episódio|épisode|folge|الحلقة|에피소드)\s*([0-9०-९౦-౯০-৯٠-٩۰-۹０-９]{1,4})(?!\p{N})/iu,
      (_,s,e)=>"S"+digits(s)+"E"+digits(e))
    .replace(/第\s*([0-9０-９]{1,3})\s*季\s*第\s*([0-9０-９]{1,4})\s*[集話]/u,(_,s,e)=>" S"+digits(s)+"E"+digits(e));
 const ep=title.match(/^(.*?)(?:\s*[-–—:|,]\s*|\s+)(?:S(?:eason)?\s*(\d{1,3})\s*[,.:|–—-]?\s*E(?:p(?:isode)?)?\.?\s*(\d{1,4})|(\d{1,3})x(\d{1,4}))\b.*$/iu);
 if(ep){
  const series=movieTitle(ep[1]);
  if(!series||/ S\d+E\d+$/i.test(series))return "";
  title=series+" S"+String(Number(ep[2]||ep[4])).padStart(2,"0")+"E"+String(Number(ep[3]||ep[5])).padStart(2,"0");
 }else{
  title=title.replace(/\s*[(\[]((?:19|20)\d\d)[)\]]$/u," $1").trim();
  if(/\b(?:season|episode|ep\.?)\s*[:#-]?\s*\d+|\bS\d{1,3}\b/i.test(title))return "";
 }
 if(!title||title.length>140||!/[a-z\p{L}\p{N}]/iu.test(title)||
    new RegExp("^(?:"+service+"(?: india)?|home|shorts|watch|watch now|browse|video(?: player)?|player|search|movies|login|sign in|profile|my account|untitled|loading[.…]*|my list|tv shows|live tv|library|settings|choose a profile)$","i").test(title)||
    /\b(?:sign in|log in|password|checkout|my profile|my account|forgot password)\b|[a-f0-9]{24,}/iu.test(title))return "";
 return title
}

let intervalStart=0,intervalEnd=0;
// Only explicit release years are search qualifiers. Keep numbers that
// belong to the name itself (for example, "Blade Runner 2049").
let qualifiedTitle="";
function useDetectedTitle(label){
 const title=movieTitle(label);
 qualifiedTitle=title&&/[([](?:19|20)\d\d[)\]]/u.test(label)&&/\s(?:19|20)\d\d$/u.test(title)?title:"";
 $("query").value=title
}
const correction=attachAlignment(()=>cues,paint);
function paint(){
 const t=Math.round(correction.subtitle(clock-Math.max(-60000,Math.min(60000,Number($("offset").value)||0))/1000)*1e6);
 say("time",clock.toFixed(3)+" s");
 let a=0,b=prefix.length;
 while(a<b){const k=(a+b)>>1;if(prefix[k]<=t)a=k+1;else b=k}
 const lines=[];
 intervalStart=0;intervalEnd=Infinity;
 if(visible&&!native&&(!remote||remote.sample))for(let i=a;i<cues.length&&cues[i].start<=t;i++)if(cues[i].end>t){
  lines.push(cues[i].text);
  intervalStart=Math.max(intervalStart,cues[i].start);intervalEnd=Math.min(intervalEnd,cues[i].end)
 }
 const showing=raw?visible:!!(remote?.liveLine&&!remote.hideLive);
 if(remote?.youtube&&remote.shown!==showing){
  remote.shown=showing;
  try{remote.port?.postMessage({kind:"visible",on:showing})}catch{}
 }
 if(remote?.youtube&&!raw&&!remote.hideLive&&remote.sample&&remote.liveLine)lines.push(remote.liveLine);
 say("caption",lines.join("\n"));syncPanel();
}
function hide(){if(remote?.youtube)remote.hideLive=true;$("swap").checked=false;visible=false;say("show","Show captions");paint()}
let dialogueJob=null,reviewChannel=null,reviewTimeout,reviewFlags=null;
function cancelReview(){
 dialogueJob?.cancel();dialogueJob=null;
 clearTimeout(reviewTimeout);reviewChannel?.close();reviewChannel=null;reviewFlags=null;
 $("screening").hidden=true;say("scanState","")
}
addEventListener("pagehide",cancelReview);
function checkDialogue(source){
 if(finder||!raw||!cues.length)return;
 $("screening").hidden=false;
 say("scanState","Checking for possible reveals on this device…");
 const done=data=>{
  dialogueJob?.cancel();dialogueJob=null;
  reviewFlags=Array.isArray(data)&&data.every(f=>f?.review_only===true&&Number.isInteger(f.cue))?data:null;
  say("scanState",reviewFlags?"Local check complete. Detection can miss reveals.":"Check interrupted. Open the editor to retry.")
 };
 const job=dialogueJob=dialogueReview.scan([cues,"",$("language").value],source,
  data=>{if(dialogueJob===job)done(data)},()=>{if(dialogueJob===job)done(null)});
}
// One transfer between extension documents. The address contains only a
// random rendezvous ID, never a title, caption, time, file path or finding.
$("inspectTrack").onclick=()=>{
 if(finder||!raw||location.protocol!=="chrome-extension:")return;
 const key="review-"+crypto.randomUUID();
 clearTimeout(reviewTimeout);reviewChannel?.close();
 const channel=reviewChannel=new BroadcastChannel(key),job=loadId;
 const finish=()=>{
  channel.close();
  if(channel===reviewChannel){clearTimeout(reviewTimeout);reviewChannel=null}
 };
 channel.onmessage=({data})=>{
  if(channel!==reviewChannel||job!==loadId||!raw||data!=="ready")return;
  try{
   const text=adjusted||decodeTrack(raw,"").text;
   channel.postMessage({text,vtt,language:$("language").value,flags:reviewFlags})
  }finally{finish()}
 };
 reviewTimeout=setTimeout(finish,15000);
 chrome.tabs.create({url:chrome.runtime.getURL("index.html#"+key)}).catch(()=>{
  if(reviewChannel===channel)say("scanState","Could not open editor. Save a copy and open it manually.");
  finish()
 })
};
// Correlate log energy with occupied cue intervals on a 100 ms grid.
// A weak, repeated or inconsistent peak must never change the viewer's clock.
function waveLevels(buffer){
 const d=new DataView(buffer),tag=i=>String.fromCharCode(...new Uint8Array(buffer,i,4));
 if(tag(0)!=="RIFF"||tag(8)!=="WAVE"||d.getUint32(4,true)+8!==d.byteLength)throw Error();
 let channels,rate;
 for(let pos=12,count=0;pos+8<=d.byteLength&&count++<128;){
  const name=tag(pos),len=d.getUint32(pos+4,true);pos+=8;
  if(pos+len>d.byteLength)throw Error();
  if(name==="fmt "){
   if(len<16||d.getUint16(pos,true)!==1||d.getUint16(pos+14,true)!==16)throw Error();
   channels=d.getUint16(pos+2,true);rate=d.getUint32(pos+4,true);
   if(![1,2].includes(channels)||rate<8000||rate>48000||rate%10||d.getUint16(pos+12,true)!==2*channels)throw Error()
  }
  if(name==="data"){
   const size=rate*channels/10,n=Math.floor(len/(2*size));
   if(!size||n<200||len>2400*size||len%(2*channels))throw Error();
   return Array.from({length:n},(_,i)=>{
    let power=0;
    for(let j=0;j<size;j++)power+=(d.getInt16(pos+2*(i*size+j),true)/32768)**2;
    return 10*Math.log10(1e-10+power/size)
   })
  }
  pos+=len+(len%2)
 }
 throw Error()
}
let audioJob=0,proposed=null,listening=false;
function resetAudio(){
 audioJob++;listening=false;proposed=null;
 $("wave").value="";$("acceptDelay").hidden=true;
 say("listen","Compare player audio");say("estimate","")
}
function suggest(levels,first){
 proposed=estimateDelay(levels,first,cues);
 $("acceptDelay").hidden=proposed===null;
 say("estimate",proposed===null?"No clear match. Keep your offset or try a longer dialogue scene.":
  "Estimated offset "+(proposed>0?"+":"")+proposed+" ms. Check the same edition before applying.")
}
$("acceptDelay").onclick=()=>{
 if(proposed===null||!raw)return;
 correction.clear();$("offset").value=proposed;paint();resetAudio();say("estimate","Offset applied. The subtitle file is unchanged.")
};
$("waveStart").oninput=$("wave").onchange=()=>{
 audioJob++;proposed=null;$("acceptDelay").hidden=true;say("estimate","")
};
$("matchWave").onclick=async()=>{
 const file=$("wave").files[0],start=$("waveStart").valueAsNumber;
 if(!raw||!file||!Number.isFinite(start)||start<0||start>864000){
  say("estimate","Load subtitles, choose a WAV excerpt and check the start time.");return
 }
 const id=++audioJob;
 proposed=null;$("acceptDelay").hidden=true;listening=false;say("listen","Compare player audio");
 try{
  if(file.size>24000000)throw Error();
  const levels=waveLevels(await file.arrayBuffer());
  if(id===audioJob)suggest(levels,Math.round(start*10))
 }catch{if(id===audioJob)say("estimate","Choose a 20–120 second mono or stereo 16-bit PCM WAV, 8–48 kHz.")}
 finally{if(id===audioJob)$("wave").value=""}
};
$("listen").onclick=()=>{
 if(listening){resetAudio();return}
 if(!linked||!raw){say("estimate","Follow an authorized player and load a track first.");return}
 resetAudio();listening=true;say("listen","Stop comparison");say("estimate","Play a dialogue scene at normal speed…")
};
$("autoLevels").onchange=()=>{
 if($("autoLevels").checked&&linked&&raw&&!listening)$("listen").click();
 else if(!$("autoLevels").checked&&listening)resetAudio()
};
$("pickLocal").onclick=()=>$("file").click();
$("popCaptions").onclick=()=>$("float").click();
$("align").onclick=()=>{
 $("alignment").open=true;$("autoAlignment").open=true;$("autoAlignment").scrollIntoView({block:"start"});$("reference").focus({preventScroll:true})
};

$("swap").onchange=()=>{
 if($("swap").checked&&linked&&raw&&$("inlineBar").checked){
  visible=true;say("show","Hide captions");paint()
 }else{$("swap").checked=false;hide()}
};
function clearTrack(){
 correction.clear();
 resetAudio();$("swap").checked=false;$("swapOption").hidden=true;$("liveTools").hidden=!linked;
 if(floating&&!floating.closed)floating.document.getElementById("backTime")?.click();
 cancelReview();
 loadId++;raw="";hide();adjusted="";$("saveCopy").hidden=true;cues=[];prefix=[];$("show").disabled=$("sendTrack").disabled=$("save").disabled=true;
 say("info","No track loaded.");$("file").value=""
}
// Only a user action starts the optional Windows helper. No page access or audio.
let remote=null;
const rememberClock="nosp.followWindows";
function clockPermission(){
 const rights={permissions:["nativeMessaging"]};
 if(chrome.runtime.getManifest().permissions.includes("nativeMessaging"))return Promise.resolve(true);
 return chrome.permissions.request(rights)
}
function rememberFollow(enabled){
 $("autoClock").checked=enabled;
 try{
  localStorage.setItem(rememberClock,enabled?"yes":"no");
 }catch{/* Session only if storage is unavailable. */}
}
function autoFollow(){
 if(raw&&serviceLabel&&!remote&&!linked&&$("autoClock").checked)startClock(true)
}
$("autoClock").onchange=async()=>{
 if(!$("autoClock").checked){
  rememberFollow(false);
  if(remote?.automatic)dropClock("Automatic sync off.");
  return
 }
 // Ask once from the user's gesture. Later activations never prompt.
 try{
  const granted=await clockPermission();
  if(!$("autoClock").checked)return;
  if(!granted)throw Error();
  rememberFollow(true);
  if(!remote)say("clockStatus","Ready. Load subtitles to follow the current movie.");
  autoFollow()
 }catch{rememberFollow(false);say("clockStatus","Native messaging permission is needed for automatic sync.")}
};
addEventListener("storage",e=>{
 if(e.key!==rememberClock)return;
 $("autoClock").checked=e.newValue==="yes";
 if(e.newValue!=="yes"&&remote?.automatic)dropClock("Automatic sync off.")
});
function clockMode(active){
 for(const id of ["play","start","manualRate","connect"])$(id).disabled=active;
 say("systemClock",active?"Disconnect clock":"Follow playback");
 $("systemClock").setAttribute("aria-pressed",String(active));
 if(active&&floating&&!floating.closed)floating.document.getElementById("backTime")?.click()
}
function dropClock(message){
 if(!remote)return;
 const old=remote;remote=null;
 if(old.youtube){ytEndSpeech(old);ytClear()}
 $("estimateTools").hidden=true;$("anchorTime").value="0";
 clearTimeout(old.watchdog);
 old.port?.disconnect();
 base=null;clockMode(false);$("start").value=clock.toFixed(3);
 say("state","Manual clock");say("play","Start manual clock");
 if(message){hide();say("notice",message);say("clockStatus",message)}
 else say("clockStatus","");
 paint()
}
function tickClock(){
 const r=remote;
 if(!r?.sample||r.youtube)return;
 const elapsed=performance.now()-r.received;
 if(elapsed>=(r.controls?2100:1250)){
  dropClock("Playback clock lost. Activate NoSpoil on the video tab again.");return
 }
 if(r.sample.state==="playing"){
  clock=Math.min(r.sample.duration,r.sample.at+elapsed*r.sample.rate/1000);
  paint()
 }
}
// Accessible timeline values can be rounded to whole seconds. Between
// readings interpolate locally, but never invent a seek or an absolute start.
function controlSample(r,msg){
 const {playing,at,duration}=msg;
 if(typeof playing!=="boolean"||![at,duration].every(Number.isFinite)||duration<0||at<0||
    at>duration||duration>864000||r.measured&&!duration){
  dropClock("Player timeline changed. Reconnect when the controls are visible.");return
 }
 const now=performance.now();
 if(r.sample?.state==="playing")clock=Math.min(r.sample.duration,r.sample.at+(now-r.received)*r.sample.rate/1000);
 const estimated=!duration;
 if(estimated&&!r.controls&&!playing){
  clearTimeout(r.watchdog);
  r.waitingSince??=now;
  if(now-r.waitingSince>20000){dropClock("Play the video and reconnect.");return}
  r.watchdog=setTimeout(()=>{if(remote===r)dropClock("Playback controls lost.")},2200);
  say("state","Waiting for playback");return
 }
 if(!estimated){
  if(r.duration&&Math.abs(duration-r.duration)>1||prefix.length&&prefix.at(-1)/1e6>duration+30){
   dropClock("Timeline or edition mismatch. Check the selected movie and subtitles.");return
  }
  if(!playing||!r.sample||r.sample.state!=="playing"||at!==r.lastAt){
   r.moved=now;clock=at
  }else if(now-r.moved>1700){
   dropClock("Player position stopped updating. Show the timeline and reconnect.");return
  }
  r.lastAt=at;r.measured=true;r.duration=duration
 }
 if(!r.controls||!r.sample||r.estimated!==estimated){
  say("clockStatus",estimated?"Estimated from connection. Only Play and Pause are visible. Match the position now and after seeks, buffering or speed changes.":"Following the accessible player timeline. Keep the controls visible.");
  say("notice",estimated?"Estimated time at 1×. Check the starting position.":"Following visible playback controls.");
  $("estimateTools").hidden=!estimated
 }
 r.controls=true;r.estimated=estimated;
 r.received=now;r.sample={state:playing?"playing":"paused",at:clock,duration:duration||864000,rate:1};
 const state=(estimated?"Estimated · ":"Controls · ")+(playing?"Playing":"Paused");
 if($("state").textContent!==state)say("state",state);
 clearTimeout(r.watchdog);
 r.watchdog=setTimeout(()=>{if(remote===r)dropClock("Player controls lost. Reconnect to follow playback.")},2100);
 paint()
}
$("anchorClock").onclick=()=>{
 const t=$("anchorTime").valueAsNumber,r=remote;
 if(!r?.estimated||!r.sample||!Number.isFinite(t)||t<0||t>864000)return;
 clock=t;r.sample.at=t;r.received=performance.now();paint()
};
function clockSample(r,msg){
 if(remote!==r)return;
 if(msg?.state==="controls"){controlSample(r,msg);return}
 const error={
  ambiguous:"Several matching sessions. Close duplicate players and reconnect.",
  unmatched:"No matching browser session. Play the title and reconnect, or use the manual clock.",
  unavailable:"No reliable Windows timeline. Use the manual clock."
 };
 if(!msg||!["playing","paused","waiting"].includes(msg.state)){
  dropClock(error[msg?.state]||"Invalid media clock.");return
 }
 if(msg.state==="waiting"){
  if(r.estimated){
   dropClock("Playback buttons lost. Reconnect and match the position.");return
  }
  clearTimeout(r.watchdog);
  r.watchdog=setTimeout(()=>{if(remote===r)dropClock("Playback clock lost.")},2200);
  r.sample=null;$("estimateTools").hidden=true;
  say("state","Waiting for playback");paint();return
 }
 const {at,duration:total,rate}=msg;
 if(![at,total,rate].every(Number.isFinite)||at<0||total<=0||total>864000||at>total||
    rate<.1||rate>16||r.duration&&Math.abs(total-r.duration)>1||
    prefix.length&&prefix.at(-1)/1e6>total+30){
  dropClock("Timeline or edition mismatch. Check the selected movie and subtitles.");return
 }
 clearTimeout(r.watchdog);
 r.watchdog=setTimeout(()=>{if(remote===r)dropClock("Clock interrupted. Reconnect when the video resumes.")},1250);
 r.controls=r.estimated=false;$("estimateTools").hidden=true;
 r.received=performance.now();r.sample=msg;r.duration=total;
 clock=at;
 const state=msg.state==="paused"?"Paused":"Following · "+rate+"×";
 if($("state").textContent!==state)say("state",state);
 if(!r.started){
  r.started=true;
  say("clockStatus","Following "+serviceLabel+" through Windows. Check the edition and turn off player CC.");
  say("notice","Clock connected. Check sync again after ads.")
 }
 paint()
}
$("systemClock").onclick=()=>startClock(false);
async function startClock(automatic){
 if(automatic&&remote)return;
 if(remote){dropClock("Clock disconnected. Start manually or reconnect.");return}
 if(linked||!serviceLabel)return;
 const r=remote={automatic};base=null;clockMode(true);paint();
 say("state","Connecting…");say("clockStatus","Matching this tab with Windows playback…");
 const problem="Windows clock unavailable. Check helper setup and native messaging access.";
 try{
  const permission={permissions:["nativeMessaging"]};
  const allowed=await (automatic?chrome.permissions.contains(permission):clockPermission());
  if(remote!==r)return;
  if(!allowed){rememberFollow(false);dropClock(problem);return}
  const tab=await chrome.tabs.get(tabId);
  if(remote!==r)return;
  const route=platforms.route(new URL(tab.url));
  // Keep full YouTube titles with separators for Windows matching. Search
  // can use a shorter name. Do not send URLs or identifiers to the host.
  const title=movieTitle(platforms.label(tab));
  if(!route.independent||route.name!==serviceLabel||title.length<2||
     tabSelection&&(tabSelection.url!==tab.url||tabSelection.title!==tab.title)){
   dropClock("Open a named video, then reconnect from that tab.");return
  }
  r.url=tab.url;r.title=tab.title;
  r.watchdog=setTimeout(()=>{if(remote===r)dropClock(problem)},6000);
  const port=r.port=chrome.runtime.connectNative("org.nospoil.clock");
  port.onMessage.addListener(msg=>clockSample(r,msg));
  port.onDisconnect.addListener(()=>{
   void chrome.runtime.lastError;
   if(remote===r)dropClock(problem)
  });
  const label=serviceLabel==="YouTube"?tab.title.replace(/^\(\d+\)\s*/u,"").replace(/\s*-\s*YouTube$/i,"").trim():tab.title;
  const request={service:serviceLabel,title,tab:label};
  if(chrome.runtime.getManifest().permissions.includes("nativeMessaging"))request.browser=/Edg\//.test(navigator.userAgent)?"edge":"chrome";
  if(request.browser&&chrome.runtime.id==="llbdogkbjcpimbcifdcbbbfdcfhgmcdl")request.controls=tab.title;
  port.postMessage(request)
 }catch{if(remote===r)dropClock(problem)}
};
addEventListener("pagehide",()=>dropClock());

// Serialized into the isolated world only after per-video authorization.
// Never query private APIs, change player state, or follow another video.
function youtubeBridge(key,videoId,language,audio,windows,openTranscript){
 const short=location.pathname.startsWith("/shorts/");
 function same(){
  if(location.protocol!=="https:"||!["www.youtube.com","youtube.com","m.youtube.com"].includes(location.hostname))return false;
  return short?location.pathname==="/shorts/"+videoId:
   location.pathname==="/watch"&&new URL(location.href).searchParams.get("v")===videoId
 }
 if(!same())return false;
 function listen(port){
  if(port.name!==key||port.sender?.id!==chrome.runtime.id)return;
  unbind();
  let closed=false,video=null,button=null,timer,track=null,count=0,lastCC="",lastScan=-1,last=-1,still=0;
  let meter,pressed=false,canAudio=audio,history=0,knownDuration=0,blocked=false,transcriptAt=-2000;
  function send(msg){if(!closed)try{port.postMessage(msg)}catch{stop()}}
  // Observe only the active player's ad state. Never read ad timing or controls.
  let observed=null,observer=null;
  function adActive(root){
   return root?.matches(".ad-showing,.ad-interrupting")||
    [...(root?.querySelectorAll(".ytp-ad-player-overlay,.ytp-ad-text,.ytp-ad-skip-button-container")||[])].some(n=>n.clientWidth&&n.clientHeight)
  }
  function observePlayer(root){
   if(root===observed)return;
   observer?.disconnect();observed=root;
   if(!root)return;
   observer=new MutationObserver(()=>{if(!closed&&adActive(root))pulse()});
   observer.observe(root,{attributes:true,attributeFilter:["class"]})
  }
  function endAudio(){
   const old=meter;meter=null;
   if(!old)return;
   if(old.proc){old.proc.onaudioprocess=null;old.proc.disconnect()}
   if(old.speech){old.speech.onend=null;old.speech.abort()}
   old.stream?.getTracks().forEach(t=>t.stop());
   old.ctx?.close().catch(()=>{})
  }
  function stop(){
   if(closed)return;
   closed=true;observePlayer(null);clearInterval(timer);button?.remove();endAudio();release();
   removeEventListener("pagehide",stop);removeEventListener("yt-navigate-start",stop);
   try{port.disconnect()}catch{}
  }
  function release(){
   if(video)for(const event of events)video.removeEventListener(event,pulse);
   video=null
  }
  async function speech(m){
   const STT=window.SpeechRecognition||window.webkitSpeechRecognition;
   const code=language==="en"?"en-US":language==="te"?"te-IN":language;
   try{
    if(!STT?.available||!("processLocally" in STT.prototype)||!code)throw Error();
    if(await STT.available({langs:[code],processLocally:true})!=="available")throw Error();
    if(meter!==m||closed)return;
    const stt=m.speech=new STT();
    stt.processLocally=true;stt.lang=code;stt.continuous=true;stt.interimResults=false;
    if(stt.processLocally!==true)throw Error();
    stt.onresult=e=>{
     if(meter!==m||closed||!same()||video.mediaKeys||video.seeking||video.readyState<3||adActive(observed))return;
     for(let i=e.resultIndex;i<e.results.length;i++)if(e.results[i].isFinal)
      send({kind:"speech",line:e.results[i][0].transcript.slice(0,480)})
    };
    stt.onend=()=>{if(meter===m)send({kind:"energyOnly"})};
    const track=m.stream.getAudioTracks()[0];
    if(!track||track.readyState!=="live")throw Error();
    stt.start(track)
   }catch{if(meter===m)send({kind:"energyOnly"})}
  }
  function windowsSpeech(m){
   const processor=m.proc=m.ctx.createScriptProcessor(2048,1,1);
   const pcm=new Int16Array(61440);
   const telugu=language==="te";
   let pos=0,quiet=0,spoken=0;
   function reset(){
    pos=quiet=spoken=0;m.pending=null
   }
   function submit(bytes){
    let data="";
    for(let i=0;i<bytes.length;i+=4096)data+=String.fromCharCode(...bytes.subarray(i,i+4096));
    m.busy=true;send({kind:"pcm",value:btoa(data)})
   }
   m.next=()=>{
    m.busy=false;
    const next=m.pending;m.pending=null;
    if(!next||closed||meter!==m||blocked||!same()||video.paused||video.seeking||
       video.mediaKeys||video.readyState<3||adActive(observed))return;
    if(performance.now()-next.at<2800)submit(next.bytes)
   };
   processor.onaudioprocess=event=>{
    if(meter!==m||closed||blocked||video.mediaKeys||video.paused||video.seeking||video.readyState<3||!same()||
       adActive(observed)){reset();return}
    const input=event.inputBuffer.getChannelData(0);
    let power=0;
    for(const v of input){
     power+=v*v;
     pcm[pos++]=Math.max(-32768,Math.min(32767,Math.round(v*32767)))
    }
    // Separate turns at 384 ms of quiet. Keep the native protocol fixed-size.
    if(telugu){
     if(power/input.length<0.000025)quiet+=input.length;
     else{quiet=0;spoken+=input.length}
     if(!spoken&&quiet>=6144){pos=2048;quiet=2048;pcm.fill(0,0,pos);return}
    }
    const boundary=telugu&&spoken>=8192&&quiet>=6144;
    if(!boundary&&pos!==pcm.length)return;
    pcm.fill(0,pos);
    const bytes=new Uint8Array(pcm.buffer);
    if(!m.busy)submit(bytes);
    else if(telugu&&spoken)m.pending={bytes:bytes.slice(),at:performance.now()};
    pos=boundary?0:telugu?16384:8192;
    if(pos)pcm.copyWithin(0,pcm.length-pos);
    quiet=spoken=0
   };
   m.source.connect(processor);processor.connect(m.ctx.destination)
  }
  function measure(){
   if(!canAudio)return null;
   try{
    if(video.mediaKeys||video.srcObject||!video.captureStream||
     !(video.currentSrc.startsWith("blob:"+location.origin+"/")||video.currentSrc.startsWith(location.origin+"/")))throw Error();
    if(!meter){
     meter={stream:video.captureStream()};
     meter.stream.getVideoTracks().forEach(t=>t.stop());
     if(meter.stream.getAudioTracks().length!==1)throw Error();
     const ctx=meter.ctx=new AudioContext(windows?{sampleRate:16000}:{});
     meter.node=ctx.createAnalyser();meter.node.fftSize=2048;
     meter.source=ctx.createMediaStreamSource(meter.stream);meter.source.connect(meter.node);
     meter.buf=new Float32Array(2048);
     meter.start=performance.now();
     if(windows)windowsSpeech(meter);else speech(meter)
    }
    const t=meter.stream.getAudioTracks()[0];
    if(t.readyState!=="live")throw Error();
    if(meter.ctx.state!=="running"||t.muted){
     if(performance.now()-meter.start>2000)throw Error();
     return null
    }
    meter.node.getFloatTimeDomainData(meter.buf);
    let energy=0;
    for(const n of meter.buf)energy+=n*n;
    return Math.round(10*Math.log10(1e-10+energy/meter.buf.length))
   }catch{endAudio();canAudio=false;send({kind:"noAudio"});return null}
  }
  function mount(root,reel){
   const gear=[...root.querySelectorAll(".ytp-settings-button,button[aria-label='Settings']")].find(el=>el.clientWidth>0);
   const more=reel?.querySelector("button[aria-label='More actions']");
   const anchor=gear||more?.closest("button-view-model")||more||reel?.querySelector("#actions ytd-menu-renderer,#actions yt-button-shape");
   if(!anchor){button?.remove();return}
   if(!button){
    button=document.createElement("button");
    button.type="button";button.title="NoSpoil · Toggle companion captions";
    button.setAttribute("aria-label","NoSpoil captions");button.setAttribute("aria-pressed",String(pressed));
    button.textContent="NS";
    button.style.cssText="display:inline-flex;align-items:center;justify-content:center;min-width:32px;color:#94f8d5;background:#122b32cc;border:1px solid #94f8d566;border-radius:10px;font:bold 14px system-ui;cursor:pointer;vertical-align:middle;padding:0";
    button.addEventListener("click",e=>{
     e.stopPropagation();e.preventDefault();
     if(e.isTrusted&&same())send({kind:"toggle"})
    });
   }
   if(button.nextElementSibling!==anchor||!button.isConnected){
    button.className=gear?"ytp-button":"";button.style.flexShrink="0";button.style.minHeight="32px";
    button.style.width=button.style.height=Math.max(32,Math.min(48,anchor.getBoundingClientRect().height||40))+"px";
    anchor.before(button)
   }
  }
  function captions(root){
   const now=performance.now();
   if(now-lastScan<350)return;
   lastScan=now;
   const tracks=Array.from(video.textTracks).filter(t=>["captions","subtitles"].includes(t.kind)&&t.mode!=="disabled"&&t.cues?.length);
   const list=tracks.find(t=>t.language?.split("-")[0]===language)||tracks.find(t=>t.mode==="showing");
   if(list&&list.cues.length<=12000&&(track!==list||count!==list.cues.length)){
    const entries=[];let size=0;
    track=list;count=list.cues.length;
    for(const cue of list.cues){
     const {startTime:a,endTime:b,text}=cue;
     if(!Number.isFinite(a)||!Number.isFinite(b)||a<0||a>=b||b>864000||typeof text!=="string"||text.length>3000||(size+=text.length)>1000000)return;
     const line=text.replace(/\r?\n\s*\n/g,"\n").trim();
     if(line)entries.push([a,b,line])
    }
    if(entries.length)send({kind:"track",entries})
   }
   if(!track){
    if(now-transcriptAt>1500){
     transcriptAt=now;
     const rows=document.querySelectorAll("ytd-transcript-segment-renderer,yt-transcript-segment-view-model,transcript-segment-view-model");
     if(!short&&openTranscript&&!rows.length&&!lastCC&&history<110){
      const metadata=document.querySelector("ytd-watch-metadata");
      if(metadata){
       const show=[...metadata.querySelectorAll("button")].find(b=>b.getAttribute("aria-label")==="Show transcript"||b.textContent.trim()==="Show transcript");
       const expand=metadata.querySelector("#expand");
       if(show?.clientWidth){openTranscript=false;show.click()}
       else if(expand?.clientWidth){expand.click()}
       else openTranscript=false
      }
     }
     if(rows.length>1&&rows.length<=12000&&rows[0].getClientRects().length){
      const entries=[];
      let size=0;
      for(const row of rows){
       const time=row.querySelector(".segment-timestamp,.ytTranscriptSegmentViewModelTimestamp,.ytwTranscriptSegmentViewModelTimestamp")?.textContent.trim();
       const text=row.querySelector(".segment-text,.ytTranscriptSegmentViewModelSegmentText,span.ytAttributedStringHost")?.textContent.trim();
       if(!text||text.length>3000||(size+=text.length)>1000000||!/^\d{1,3}(?::[0-5]\d){1,2}$/.test(time||"")){entries.length=0;break}
       const at=time.split(":").reduce((a,x)=>a*60+Number(x),0);
       if(at>=video.duration||entries.length&&at<entries.at(-1)[0]){entries.length=0;break}
       if(entries.length&&entries.at(-1)[0]===at){
        entries.at(-1)[2]+=" "+text;continue
       }
       if(entries.length)entries.at(-1)[1]=Math.min(at,entries.at(-1)[0]+8);
       entries.push([at,Math.min(video.duration,at+5),text])
      }
      if(entries.length){track="transcript";send({kind:"track",entries,estimated:true});return}
     }
    }
    const line=[...root.querySelectorAll(".ytp-caption-segment,.caption-visual-line .ytp-caption-segment")].filter(n=>n.getClientRects().length).slice(0,16)
     .map(n=>n.textContent).join(" ").replace(/\s+/g," ").trim().slice(0,480);
    if(line!==lastCC){lastCC=line;send({kind:"line",line})}
   }
  }
  function wait(reason){
   if(reason==="Buffering"||reason==="Seeking"){
    holdSince??=performance.now();
    if(performance.now()-holdSince>8000)reason="Waiting for YouTube playback to resume";
   }else holdSince=null;
   endAudio();last=-1;still=0;lastCC="";blocked=true;
   send({kind:"wait",reason})
  }
  let holdSince=null;
  const events=["pause","playing","waiting","seeking","seeked","ratechange","emptied","encrypted","ended"];
  function pulse(event){
   if(closed)return;
   if(!same()){stop();return}
   const reels=short?[...document.querySelectorAll("ytd-reel-video-renderer")].filter(item=>{
    const v=item.querySelector("video");
    if(!v||!v.clientWidth)return false;
    const b=v.getBoundingClientRect();
    return Math.min(b.bottom,innerHeight)-Math.max(b.top,0)>Math.min(b.height,innerHeight)*.55
   }):[];
   const reel=reels.length===1?reels[0]:null;
   if(short&&!reel){button?.remove();wait("Waiting for the active Short");return}
   const root=(reel||document).querySelector("#movie_player,.html5-video-player")||reel;
   observePlayer(root);
   if(!root){button?.remove();wait("Player unavailable");return}
   if(adActive(root)){
    button?.remove();wait("Ad break");return
   }
   if(!short&&[...root.querySelectorAll(".ytp-error,.ytp-error-content-wrap")].some(n=>n.clientWidth&&n.clientHeight)){
    button?.remove();wait("YouTube playback error. Retry in the player and reconnect if the page reloads.");return
   }
   const candidates=[...root.querySelectorAll("video")].filter(v=>v.getClientRects().length&&v.clientWidth>0&&v.clientHeight>0);
   if(candidates.length!==1){button?.remove();wait("Waiting for one video");return}
   const v=candidates[0];
   if(video!==v){
    endAudio();release();video=v;last=-1;track=null;count=0;
    for(const name of events)video.addEventListener(name,pulse)
   }
   if(event?.type==="encrypted"||v.mediaKeys){canAudio=false;endAudio();send({kind:"noAudio"})}
   mount(root,reel);
   const at=v.currentTime,duration=v.duration,rate=v.playbackRate;
   if(event?.type==="waiting"||v.readyState<3||event?.type==="seeking"||v.seeking||v.ended||!Number.isFinite(duration)||duration<=0||duration>864000||
    !Number.isFinite(at)||at<0||at>duration||rate<.1||rate>16){
    wait(v.seeking?"Seeking":v.ended?"Ended":"Buffering");return
   }
   if(knownDuration&&Math.abs(duration-knownDuration)>1){wait("Checking video duration");return}
   if(!v.paused&&last===at){
    if(!still)still=performance.now();
    if(!blocked&&performance.now()-still>400){wait("Buffering");return}
   }else still=0;
   if(blocked){
    // Hold until the content clock advances again, even if readyState
    // has recovered ahead of the first frame.
    if(!v.paused&&(last<0||last===at)){wait("Buffering");last=at;return}
    blocked=false;history=0;holdSince=null
   }
   if(++history<3)return;
   last=at;knownDuration=duration;
   const level=v.paused?null:measure();
   send({kind:"time",at,duration,rate,paused:v.paused,level,button:!!button?.isConnected});
   try{captions(root)}catch{/* Unreadable track. The independent file picker remains available. */}
  }
  port.onMessage.addListener(msg=>{
   if(msg.kind==="stop")stop();
   if(msg.kind==="next"&&meter)meter.next?.();
   if(msg.kind==="speechOff"){
    windows=false;
    if(meter?.proc){meter.proc.onaudioprocess=null;meter.proc.disconnect();speech(meter)}
   }
   if(msg.kind==="visible"){pressed=!!msg.on;button?.setAttribute("aria-pressed",String(pressed))}
  });
  port.onDisconnect.addListener(stop);
  addEventListener("pagehide",stop);
  addEventListener("yt-navigate-start",stop);
  timer=setInterval(pulse,100);pulse()
 }
 function unbind(){chrome.runtime.onConnect.removeListener(listen);clearTimeout(limit)}
 const limit=setTimeout(unbind,5000);
 chrome.runtime.onConnect.addListener(listen);
 return true
}

function youtubeId(href){
 try{
  const url=new URL(href);
  if(url.protocol!=="https:"||!["youtube.com","www.youtube.com","m.youtube.com"].includes(url.hostname))return "";
  const id=url.pathname==="/watch"?url.searchParams.get("v"):url.pathname.match(/^\/shorts\/([\w-]{11})$/)?.[1];
  return id&&/^[\w-]{11}$/.test(id)?id:""
 }catch{return ""}
}
function ytClear(){
 $("ytTranscript").checked=$("ytTranscript").disabled=false;
 $("ytGrant").checked=$("ytAudio").checked=false;$("ytStart").disabled=true;
 $("ytGrant").disabled=$("ytAudio").disabled=false;
 say("ytStatus","");say("ytFinding","");say("ytTrack","")
}
function ytReview(r,line,source){
 if(!line)return;
 const rows=source==="speech"?r.speech:r.lines;
 if(rows.at(-1)?.text===line&&clock-rows.at(-1).start/1e6<5)return;
 const row={id:++r.num,start:Math.round(clock*1e6),end:Math.round(clock*1e6)+100000,text:line};
 // Adjacent fragments from one speech window can arrive together.
 const prev=rows.at(-1);
 if(prev&&prev.end>row.start)prev.end=Math.max(prev.start+1,row.start);
 if(prev&&prev.end>row.start){row.start=prev.end;row.end=row.start+100000}
 rows.push(row);if(rows.length>6)rows.shift();
 const flagged=dialogueReview.detect(rows,"",$("language").value).some(f=>f.cue===row.id);
 if(flagged){
  r.riskUntil=clock+2;
  say("ytFinding",source==="speech"?"Possible spoken reveal · local speech review":"Possible reveal in the current caption · review timing")
 }
}
function ytEndSpeech(r){
 clearTimeout(r.speechTimer);
 const speech=r.local;r.local=null;speech?.disconnect()
}
function ytLocalSpeech(r,value){
 if(!r.windows||r.speechOff||typeof value!=="string"||value.length!==163840)return;
 function fail(){
  if(remote!==r)return;
  ytEndSpeech(r);r.speechOff=true;r.audio="Audio levels only";
  r.port.postMessage({kind:"speechOff"})
 }
 try{
  if(!r.local){
   const port=r.local=chrome.runtime.connectNative("org.nospoil.clock");
   port.onDisconnect.addListener(()=>{void chrome.runtime.lastError;if(r.local===port)fail()});
   port.onMessage.addListener(msg=>{
    if(r.local!==port||remote!==r||msg.ready)return;
    clearTimeout(r.speechTimer);
    r.port.postMessage({kind:"next"});
    if(!msg.text)r.audio="Local speech · listening";
    if(typeof msg.text==="string"&&msg.text&&r.sample)ytUpdate(r,{kind:"speech",line:msg.text})
   });
   port.postMessage({service:"YouTube",browser:/Edg\//.test(navigator.userAgent)?"edge":"chrome",speech:$("language").value})
  }
  r.local.postMessage(value);
  r.speechTimer=setTimeout(fail,6000)
 }catch{fail()}
}
function ytUpdate(r,m){
 if(remote!==r)return;
 if(m.kind==="pcm"){if(r.sample&&!r.hold)ytLocalSpeech(r,m.value);else r.port.postMessage({kind:"next"});return}
 if(m.kind==="noAudio"){ytEndSpeech(r);r.audio="Audio unavailable";return}
 if(m.kind==="energyOnly"){r.audio="Audio levels only";return}
 if(m.kind==="toggle"){
  if(raw)$("show").click();
  else if(r.liveLine){r.hideLive=!r.hideLive;paint()}
  else chrome.windows.getCurrent().then(w=>chrome.windows.update(w.id,{focused:true})).catch(()=>{});
  return
 }
 if(m.kind==="track"&&!raw&&!r.loading&&Array.isArray(m.entries)&&m.entries.length<=12000){
  r.loading=true;
  say("ytTrack","Reading the authorized caption track…");
  loadText(nativeText(m.entries)).then(()=>{
   if(remote===r)say("ytTrack",raw?(m.estimated?"Visible transcript imported with estimated end times.":"Player captions imported for local review."):"Could not import this track. Choose an SRT or VTT.")
  }).finally(()=>{r.loading=false});
  return
 }
 if(m.kind==="line"&&typeof m.line==="string"&&!raw&&r.sample){
  r.liveLine=m.line;r.hasCC=!!m.line;r.speechUntil=0;
  say("ytTrack",m.line?"Reviewing visible CC locally · no full track":"No readable track. Turn on CC for live review or choose a file.");
  ytReview(r,m.line,"caption");return
 }
 if(m.kind==="speech"&&r.sample&&!r.hold&&typeof m.line==="string"){
  r.audio=r.local?($("language").value==="te"?"Local Telugu speech":"Local Whisper"):"On-device speech";
  if(!raw&&!r.hasCC){
   r.liveLine=m.line;r.speechUntil=clock+4;
   say("ytTrack","Local speech estimate · check the words against the audio")
  }
  ytReview(r,m.line,"speech");return
 }
 if(m.kind!=="time"&&m.kind!=="wait")return;
 clearTimeout(r.watchdog);
 r.watchdog=setTimeout(()=>{if(remote===r)dropClock("Video updates stopped. Reconnect to resume.")},3000);
 if(m.kind==="wait"){
  if(r.hold===m.reason&&!r.sample)return;
  r.hold=m.reason;r.sample=null;ytReset(r);say("state",m.reason);say("ytStatus","Captions held · "+m.reason);paint();return
 }
 r.hold=null;
 const {at,rate,duration:d}=m;
 if(![at,rate,d].every(Number.isFinite)||at<0||d<=0||at>d||d>864000||rate<.1||rate>16)return;
 if(r.sample&&(at<clock-.1||at>clock+1.3))ytReset(r);
 r.sample={at,state:m.paused?"paused":"playing",rate,duration:d};r.duration=d;
 r.received=performance.now();clock=at;
 const status=(m.button?"NS button connected":"Following video without button")+(r.audio?" · "+r.audio:"");
 if($("ytStatus").textContent!==status)say("ytStatus",status);
 say("state",m.paused?"Paused":"YouTube · "+rate+"×");
 if(r.speechUntil&&at>r.speechUntil){r.liveLine="";r.speechUntil=0}
 if(r.riskUntil&&at>r.riskUntil){say("ytFinding","");r.riskUntil=0}
 if(!m.paused&&raw&&reviewFlags){
  if(r.flags!==reviewFlags){
   r.flags=reviewFlags;
   const ids=new Set(reviewFlags.map(f=>f.cue));
   r.flagged=cues.filter(c=>ids.has(c.id))
  }
  const cue=r.flagged.find(c=>c.start<=at*1e6&&at*1e6<c.end);
  if(cue){
   if(r.cue!==cue){r.cue=cue;r.quiet=0;r.sound=false}
   if(Number.isFinite(m.level)){
    if(m.level>-48)r.sound=true;
    if(!r.sound)r.quiet++
   }
   r.riskUntil=cue.end/1e6;
   say("ytFinding",r.quiet>=3?"Possible early reveal · quiet audio at caption onset":"Possible reveal · check this caption’s timing")
  }
 }
 paint()
}
function ytReset(r){
 ytEndSpeech(r);r.lines=[];r.speech=[];r.lastLine="";r.liveLine="";r.hasCC=false;r.speechUntil=0;r.riskUntil=0;r.cue=null;say("ytFinding","")
}
$("ytGrant").onchange=()=>{$("ytStart").disabled=!$("ytGrant").checked};
$("ytStart").onclick=async()=>{
 if(!$("ytGrant").checked||linked)return;
 const audio=$("ytAudio").checked;
 dropClock();base=null;
 const r=remote={youtube:true,automatic:false,num:0,lines:[],speech:[],audio:audio?"Checking local audio":""};
 clockMode(true);paint();$("ytTranscript").disabled=$("ytGrant").disabled=$("ytAudio").disabled=$("ytStart").disabled=true;
 try{
  const tab=await chrome.tabs.get(tabId);
  const id=youtubeId(tab.url);
  if(remote!==r)return;
  if(!id||id!==$("ytTools").dataset.video)throw Error();
  r.videoId=id;
  if(!raw&&$("ytTranscript").checked&&new URL(tab.url).pathname.startsWith("/shorts/")){
   r.switching=true;
   say("ytStatus","Opening the same Short in watch view…");
   const url=new URL("/watch?v="+id,tab.url);
   await chrome.tabs.update(tabId,{url:url.href});
   const until=performance.now()+45000;
   for(;;){
    await new Promise(resolve=>setTimeout(resolve,250));
    if(remote!==r)return;
    const current=await chrome.tabs.get(tabId);
    if(youtubeId(current.url)!==id||performance.now()>until)throw Error();
    if(current.status==="complete"&&new URL(current.url).pathname==="/watch")break
   }
   r.switching=false;
   $("ytTranscriptLabel").textContent="Open the video description and Show transcript panel if no readable track is available."
  }
  r.windows=audio&&chrome.runtime.id==="llbdogkbjcpimbcifdcbbbfdcfhgmcdl";
  const key=crypto.randomUUID();
  const [injected]=await chrome.scripting.executeScript({target:{tabId},func:youtubeBridge,args:[key,id,$("language").value,audio,r.windows,!raw&&$("ytTranscript").checked]});
  if(remote!==r)return;
  if(!injected?.result||!injected.documentId)throw Error();
  r.port=chrome.tabs.connect(tabId,{documentId:injected.documentId,name:key});
  r.port.onMessage.addListener(m=>ytUpdate(r,m));
  r.port.onDisconnect.addListener(()=>{
   void chrome.runtime.lastError;
   if(remote===r)detach("YouTube player changed. Reopen NoSpoil for the next video.")
  });
  r.watchdog=setTimeout(()=>{if(remote===r)dropClock("Could not follow the player.")},6000);
  say("clockStatus","Following this video directly. Disconnect clock removes the button.");
  say("ytTrack",raw?"Using the current file.":"Checking exposed tracks. Turn on CC or open Show transcript on the video.");
  useDetectedTitle(platforms.label(tab))
 }catch{if(remote===r)dropClock("Open a supported watch page or Short and activate NoSpoil again.")}
};

function manualNow(){return base.at+(performance.now()-base.since)*base.rate/1000}
function manualRate(){return Number($("manualRate").value)||1}
$("manualRate").onchange=()=>{
 if(base!=null)base={at:manualNow(),since:performance.now(),rate:manualRate()}
};
function setClock(){
 if(remote&&(!document.hidden||!floating||floating.closed))tickClock();
 if(base!=null&&(!document.hidden||!floating||floating.closed)){clock=manualNow();paint()}
 requestAnimationFrame(setClock)
}
setClock();
function release(){
 if(documentId&&connection)probe("stop").catch(()=>{});
 documentId="";connection=""
}
addEventListener("pagehide",release);
function detach(reason){
 dropClock();ytClear();$("autoLevels").checked=false;
 floatEpoch++;
 $("quick").disabled=false;
 tabSelection=null;qualifiedTitle="";$("inlineBar").checked=false;
 if(floating&&!floating.closed)floating.close();floating=null;
 release();
 generation++;$("fallback").value="";linked=false;native=false;base=null;$("manualRate").disabled=false;$("manualRate").value="1";duration=clock=0;
 clearTrack();$("native").disabled=true;
 $("connect").disabled=false;$("play").disabled=false;say("play","Start manual clock");
 say("state","Manual clock");say("notice",reason);$("query").value="";$("rights").checked=false;
 $("auto").checked=false;$("authorized").checked=false;$("offset").value=0;$("start").value=0;resetResults()
}
$("revoke").onclick=async()=>{
 rememberFollow(false);detach("Cleared.");
 const rights=Object.values(fileGrants).flat().map(origin=>({origins:[origin]}));
 if(!chrome.runtime.getManifest().permissions.includes("nativeMessaging"))rights.push({permissions:["nativeMessaging"]});
 try{
  for(const permission of rights)if(await chrome.permissions.contains(permission))await chrome.permissions.remove(permission);
  const remains=await Promise.all(rights.map(x=>chrome.permissions.contains(x)));
  say("notice",remains.some(Boolean)?"Check the browser extension permissions.":"Optional permissions cleared. Close the original tab to end its temporary grant.")
 }catch{say("notice","Check permissions in the browser extension settings.")}
};
$("stop").onclick=()=>detach("Stopped. Original player unchanged.");
$("authorized").onchange=()=>{if(!$("authorized").checked)detach("Permission withdrawn.")};
$("show").onclick=()=>{
 if(visible||native){hide();return}
 visible=true;say("show","Hide captions");paint()
};
$("offset").oninput=paint;
onkeydown=e=>{if(e.altKey&&e.key.toLowerCase()==="o"){e.preventDefault();hide();$("offset").value=0}};
$("play").onclick=()=>{
 if(linked)return;
 if(base==null){
  const at=Number($("start").value);if(!Number.isFinite(at)||at<0||at>864000)return;
  clock=at;base={at,since:performance.now(),rate:manualRate()};say("play","Pause");say("state","Manual · playing")
 }else{clock=manualNow();base=null;$("start").value=clock.toFixed(3);say("play","Start manual clock");say("state","Manual · paused")}
 paint()
};
$("start").oninput=()=>{if(base==null&&!linked){clock=Math.max(0,Math.min(864000,Number($("start").value)||0));paint()}};
// Executed in the isolated world on one explicitly authorized top frame.
// No player state changes. The isolated state is dropped when the document changes.
function sample(op,id,language,origin,display,audioRequest){
 // Only the selected, same-origin media element on an authorized page.
 // The comparison returns level bins only. Never request a tab or microphone.
 function meter(s,request){
  if(s.meter&&s.meter.id!==request)s.meter.stop();
  if(!request)return null;
  const v=s.video,w=s.doc.defaultView;
  if(v.mediaKeys||v.srcObject||!v.captureStream||!v.currentSrc.startsWith(s.doc.location.origin+"/"))return {error:true};
  if(!s.meter){
   const m={id:request,levels:[],first:null};
   const stop=()=>{
    w.clearInterval(m.tick);w.clearTimeout(m.limit);
    for(const event of ["emptied","encrypted","seeking","ended","ratechange"])v.removeEventListener(event,stop);
    w.removeEventListener("pagehide",stop);
    m.stream?.getTracks().forEach(t=>t.stop());m.context?.close().catch(()=>{});
    if(s.meter===m)s.meter=null
   };
   m.stop=stop;s.meter=m;
   try{
    m.stream=v.captureStream();
    m.stream.getVideoTracks().forEach(t=>t.stop());
    if(m.stream.getAudioTracks().length!==1)throw Error();
    const ctx=m.context=new w.AudioContext();
    const node=ctx.createAnalyser();node.fftSize=2048;
    m.source=ctx.createMediaStreamSource(m.stream);m.source.connect(node);
    const samples=new Float32Array(node.fftSize);
    for(const event of ["emptied","encrypted","seeking","ended","ratechange"])v.addEventListener(event,stop);
    w.addEventListener("pagehide",stop);
    m.tick=w.setInterval(()=>{
     if(v.paused||v.seeking||v.playbackRate!==1||v.mediaKeys||v.currentSrc!==s.src||!v.isConnected)return;
     const frame=Math.floor(10*v.currentTime);
     if(m.first===null)m.first=frame;
     const i=frame-m.first;
     if(i<0||i>=400){m.done=true;return}
     node.getFloatTimeDomainData(samples);
     let power=0;for(const a of samples)power+=a*a;
     m.levels[i]=Math.max(m.levels[i]??-100,10*Math.log10(1e-10+power/samples.length))
    },45)
   }catch{stop();return {error:true}}
  }
  const m=s.meter;
  w.clearTimeout(m.limit);m.limit=w.setTimeout(m.stop,1400);
  if(m.context.state!=="running"||v.playbackRate!==1){m.stop();return {error:true}}
  if(!m.done)return {seconds:Math.floor(m.levels.length/10)};
  const result={first:m.first,levels:Array.from({length:400},(_,i)=>m.levels[i]??null)};
  m.stop();return result
 }

 // Only called inside an explicitly authorized ordinary player document.
 // No inline scripts are evaluated. Only a bounded list of public fields is inspected.
 function movieFields(doc,video){
  const values=[],signatures=[];
  const remember=(node,read)=>{
   const before=read(node);
   signatures.push(()=>node.isConnected&&read(node)===before);
   return before
  };
  const linkedItems=new Map();
  const resolve=ref=>linkedItems.get(ref?.["@id"])||ref;
  const collect=item=>{
   if(!item||typeof item!=="object")return;
   const kind=[item["@type"]].flat().map(x=>String(x).split("/").pop());
   const name=typeof item.name==="string"?item.name:"";
   if(kind.includes("TVEpisode")||kind.includes("Episode")){
    const parent=resolve(item.partOfSeason);
    const series=resolve(item.partOfSeries)?.name||resolve(parent?.partOfSeries)?.name;
    const season=parent?.seasonNumber??item.seasonNumber;
    const episode=item.episodeNumber;
    values.push({kind:0,title:typeof series==="string"&&/^\d{1,3}$/.test(season)&&/^\d{1,4}$/.test(episode)?series+" S"+season+"E"+episode:""});
   }else if(kind.includes("Movie")||kind.includes("VideoObject")){
    const year=kind.includes("Movie")&&typeof item.datePublished==="string"&&item.datePublished.match(/^(?:19|20)\d\d\b/)?.[0];
    if(name)values.push({kind:kind.includes("Movie")?1:2,title:name+(year&&!name.includes(year)?" ("+year+")":"")})
   }
  };
  const scripts=doc.querySelectorAll('script[type="application/ld+json"]');
  let budget=196608;
  const items=[];
  for(const script of Array.from(scripts).slice(0,8)){
   const text=script.textContent;
   if(text.length>budget)continue;
   budget-=text.length;
   remember(script,n=>n.textContent);
   try{
    const obj=JSON.parse(text);
    for(const item of (Array.isArray(obj)?obj:[obj]).slice(0,24)){
     items.push(item,item?.mainEntity);
     if(Array.isArray(item?.["@graph"]))items.push(...item["@graph"].slice(0,40))
    }
   }catch{/* Broken structured data. */}
  }
  for(const item of items){
   const key=item?.["@id"];
   if(typeof key==="string"&&key&&key.length<=500&&item["@type"])linkedItems.set(key,item)
  }
  for(const item of items)collect(item);
  const read=sel=>{
   const node=doc.querySelector(sel);
   if(!node)signatures.push(()=>!doc.querySelector(sel));
   return node?remember(node,n=>n.content||"").slice(0,301):""
  };
  const title=read('meta[property="og:title"]')||read('meta[name="twitter:title"]');
  const series=read('meta[property="video:series"]'),season=read('meta[property="video:season"]'),episode=read('meta[property="video:episode"]');
  if(episode||season){
   const show=series||title;
   values.push({kind:0,title:show&&/^\d{1,3}$/.test(season)&&/^\d{1,4}$/.test(episode)?show+" S"+season+"E"+episode:""})
  }
  if(title)values.push({kind:3,title});
  const videoTitle=remember(video,n=>n.getAttribute("title"));
  if(videoTitle)values.push({kind:4,title:videoTitle});
  const desc=read('meta[property="og:description"]')||read('meta[name="description"]');
  const label=desc.match(/^(?:watch|title:|movie:)\s*[“"]([^"”]{1,120})["”](?:\s|$|[.,])/i);
  if(label)values.push({kind:5,title:label[1]});
  if(!values.length&&doc.defaultView?.navigator.mediaSession){
   const session=doc.defaultView.navigator.mediaSession;
   const label=session.metadata?.title;
   if(label){
    values.push({kind:6,title:label});
    signatures.push(()=>session.metadata?.title===label)
   }
  }
  const now=()=>doc.querySelectorAll('script[type="application/ld+json"]').length===scripts.length&&signatures.every(fn=>fn());
  const candidates=values.sort((a,b)=>a.kind-b.kind);
  const preferred=candidates.filter(x=>x.kind===candidates[0]?.kind);
  return {now,titles:preferred.length>10?[""]:preferred.map(x=>x.title.length<=300?x.title:""),kind:candidates[0]?.kind}
 }

 function playerControls(s,data){
  const {video:v,doc}=s,win=doc.defaultView;
  if(!data){s.dispose?.();return null}
  if(!s.host){
   const host=doc.createElement("div");
   const shadow=host.attachShadow({mode:"closed"});
   const bar=doc.createElement("div"),line=doc.createElement("div");
   const css=(el,rules)=>{el.style.cssText=rules};
   const safe="all:initial;box-sizing:border-box;direction:ltr;font:600 14px/1.3 system-ui,sans-serif;color:white;";
   css(host,safe+"position:fixed;z-index:2147483646;pointer-events:none;overflow:hidden;");
   css(bar,safe+"display:flex;align-items:center;position:absolute;top:10px;right:10px;gap:2px;pointer-events:auto;padding:4px;border-radius:12px;background:#0b151ef2;box-shadow:0 2px 12px #0005;");
   css(line,safe+"position:absolute;inset:auto 5% 19%;unicode-bidi:plaintext;white-space:pre-line;overflow-wrap:anywhere;text-align:center;max-height:52%;overflow:hidden;font-size:clamp(16px,2.3vw,36px);text-shadow:0 2px 4px #000;pointer-events:none;");
   const text=doc.createElement("span");
   css(text,"background:#060a0ee6;box-decoration-break:clone;padding:0 .25em;line-height:1.45");
   line.append(text);shadow.append(line,bar);
   // Anchor before the player's existing Settings control. Never replace it.
   const dock=doc.createElement("span"),slot=dock.attachShadow({mode:"closed"});
   const opener=doc.createElement("button");
   opener.type="button";opener.title="NoSpoil subtitles";
   opener.setAttribute("aria-label","NoSpoil subtitles");
   opener.setAttribute("aria-expanded","false");
   css(dock,safe+"display:inline-flex;align-items:center;justify-content:center;flex:0 0 auto;pointer-events:auto;vertical-align:middle;");
   css(opener,safe+"width:100%;height:100%;border-radius:50%;display:grid;place-items:center;cursor:pointer;outline-offset:-3px;background:rgba(0,0,0,.22)");
   const svg=doc.createElementNS("http://www.w3.org/2000/svg","svg");
   svg.setAttribute("viewBox","0 0 24 24");svg.setAttribute("width","25");svg.setAttribute("height","25");
   svg.setAttribute("aria-hidden","true");
   const path=doc.createElementNS(svg.namespaceURI,"path");
   path.setAttribute("d","M5 4h14a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2ZM7 9h10M7 13h4m3 0h3M7 16h6");
   path.setAttribute("stroke","currentColor");path.setAttribute("stroke-width","1.9");
   path.setAttribute("stroke-linecap","round");path.setAttribute("fill","none");
   svg.append(path);opener.append(svg);slot.append(opener);
   let open=false,anchor=null,ownerSlot=false,checkAt=0;
   function expand(yes){
    open=yes;opener.setAttribute("aria-expanded",String(open));
    bar.style.display=open?"flex":"none";
    if(open)toggle.focus();else opener.focus()
   }
   bar.style.display="none";
   opener.onclick=e=>{if(e.isTrusted){e.stopPropagation();expand(!open)}};
   opener.onfocus=opener.onmouseenter=()=>opener.style.outline="2px solid #91edcb";
   opener.onblur=opener.onmouseleave=()=>opener.style.outline="";
   // Do not pass keyboard commands intended for the menu through to a player.
   for(const root of [slot,shadow])root.addEventListener("keydown",e=>{
    if(["Enter"," ","Escape","ArrowLeft","ArrowRight"].includes(e.key))e.stopPropagation();
    if(e.key==="Escape")expand(false)
   });
   // An authorized owner can reserve an empty, size-stable light DOM
   // container next to Settings, including a named slot projected into a
   // closed component. Never query the closed tree or replace host nodes.
   function reserved(node){
    return !!v.id&&node.matches("span[data-nosp-slot-for],div[data-nosp-slot-for]")&&
     node.getAttribute("data-nosp-slot-for")===v.id&&
     node.ownerDocument===doc&&!node.closest('button,a,input,[role="button"],[contenteditable],[inert],[hidden],[aria-hidden=true],[aria-disabled=true]')&&
     node.childNodes.length<=1&&(!node.firstChild||node.firstChild===dock)
   }
   // Invalidate cached geometry when the player reuses a control node.
   // Mutation callbacks never touch playback or the DOM. Coalesce work
   // into the next validated clock sample, and ignore our own dock moves.
   const changes=new win.MutationObserver(records=>{
    for(const r of records){
     if(r.target===dock||r.target===host)continue;
     if(r.type==="childList"&&[...r.addedNodes,...r.removedNodes].every(n=>n===dock||n===host))continue;
     if(r.type==="childList"&&r.target.nodeType===1&&!r.target.closest('button,[role="button"]')&&
        ![...r.addedNodes,...r.removedNodes].some(n=>n.nodeType===1))continue;
     checkAt=0;break
    }
   });
   const watch={childList:true,subtree:true,attributes:true,attributeFilter:[
    "aria-label","aria-labelledby","aria-hidden","aria-disabled","title","disabled",
    "hidden","inert","aria-controls","role","aria-orientation","data-nosp-settings","data-nosp-slot-for","data-plyr",
    "data-testid","data-uia","data-tooltip-target-id","data-tooltip-text","data-title"
   ]};
   function linkedToolbar(node){
    const tools=node.closest('[role="toolbar"][aria-controls]');
    return !!v.id&&tools&&tools.getAttribute("aria-controls")===v.id&&
     v.getRootNode().getElementById(v.id)===v&&tools.getRootNode()===v.getRootNode()
   }
   // Layout hints are evaluated only inside the already authorized, single-video
   // surface. They never select an origin, grant access or initiate injection.
   const railSelector='.ytp-right-controls,.ytp-right-controls-left,.ytp-right-controls-right,.atvwebplayersdk-controls-container,[role="toolbar"],[data-testid="player-controls"],.vjs-control-bar,.shaka-controls-button-panel,.plyr__controls';
   const gearHint='.ytp-settings-button,[data-tooltip-target-id="ytp-settings-button"],.atvwebplayersdk-settings-button,[data-testid="settings-button"],[data-testid="player-settings"],[data-uia="control-settings"]';
   const captionHint='[data-uia="control-audio-subtitle"],[data-testid="audio-subtitles-button"],.ytp-subtitles-button';
   function playerRail(node){
    const rail=node.closest(railSelector);
    if(!rail||rail.querySelector("video")||rail.hasAttribute("aria-controls")&&!linkedToolbar(node))return false;
    // An unlinked upper row must contain a player-specific peer control.
    const peer='[data-uia="control-play-pause"],[data-uia="control-fullscreen"],.ytp-fullscreen-button,.ytp-subtitles-button,.atvwebplayersdk-fullscreen-button,[data-testid="fullscreen-button"],[data-plyr="fullscreen"],.vjs-fullscreen-control,.shaka-fullscreen-button';
    return Array.from(rail.querySelectorAll(peer)).some(other=>other!==node&&usable(other)&&
     !other.closest('[hidden],[inert],[aria-hidden=true],[role="menu"],[role="dialog"]'))
   }
   function usable(node){
    if(node.checkVisibility&&!node.checkVisibility({opacityProperty:true,visibilityProperty:true}))return false;
    const style=win.getComputedStyle(node);
    return style.visibility==="visible"&&style.pointerEvents!=="none"&&style.opacity!=="0"
   }
   function inBand(node,b,area){
    if(b.top<area.top-2||b.bottom>area.bottom+6||b.left<area.left-2||b.right>area.right+3)return false;
    // Upper or vertical toolbars require an unambiguous link to this video.
    return b.top>=area.top+area.height*.5||linkedToolbar(node)||reserved(node)||playerRail(node)
   }
   function siblingFor(node){
    // Plyr already reserves a row in its controls item. Its popup is a
    // separate child in that row, so leave the button beside the trigger.
    if(node.matches('.plyr__menu > button[data-plyr="settings"]'))return node;
    const menu=node.closest("media-menu, .dplayer-setting")||node.closest("media-tooltip");
    if(menu)return menu;
    // A trigger can own a popup, tooltip or focus boundary. Insert beside
    // its single-control wrapper, never in the trigger or the popup itself.
    let item=node;
    for(let depth=0;depth<3;depth++){
     const box=item.parentElement;
     if(!box||box.matches(railSelector)||box.matches('[role="group"],media-control-bar')||
        box.querySelector('video')||box.contains(v))break;
     const others=Array.from(box.children).filter(n=>n!==item&&n!==dock&&
      !n.matches('[role="menu"],[role="tooltip"],[role="listbox"],[hidden],script,style'));
     if(others.length)break;
     if(!box.parentElement?.matches(railSelector+', [role="group"]')&&
        !box.querySelector('[role="menu"],[role="tooltip"],[role="listbox"]'))break;
     item=box
    }
    return item
   }
   function settings(area){
    changes.disconnect();
    const parent=node=>node.parentElement||node.getRootNode()?.host;
    let group=v.parentElement||v.getRootNode();
    let alternative=null;
    for(let depth=0;group&&group!==doc.body&&group!==doc&&depth<6;depth++,group=parent(group)){
     if(group.querySelectorAll("video").length>1)return null;
     // A toolbar can live inside its own open web component, separate from
     // the video. Keep the search inside this player and bound the work.
     const roots=[group],buttons=[],slots=[];
     let budget=1600;
     for(const root of roots){
      changes.observe(root,watch);
      if(Array.from(root.querySelectorAll("video")).some(item=>item!==v))return null;
      const walker=doc.createTreeWalker(root,NodeFilter.SHOW_ELEMENT);
      let node;
      while((node=walker.nextNode())&&--budget>0){
       if(node.shadowRoot&&roots.length<24)roots.push(node.shadowRoot);
       const holder=reserved(node);
       if(!holder&&!node.matches('button,[role="button"],media-menu-button,media-settings-menu-button,media-fullscreen-button,.art-control-setting,xg-icon.xgplayer-fullscreen'))continue;
       if(node.disabled||node.closest('[inert],[aria-hidden=true],[aria-disabled=true],[hidden],[role="menu"],[role="listbox"],[role="dialog"],[contenteditable=true]'))continue;
       if(node.closest('[role="toolbar"][aria-controls]')&&!linkedToolbar(node))continue;
       const b=node.getBoundingClientRect();
       if(b.width<20||b.height<20||!inBand(node,b,area)||!usable(node))continue;
       if(holder){
        if(b.width>=32&&b.height>=32&&b.width<=72&&b.height<=72)slots.push(node)
       }else buttons.push(node)
      }
      if(budget<=0)break
     }
     if(slots.length)return slots.length===1?slots[0]:null;
     const candidates=buttons.filter(b=>{
      const label=b.getAttribute("aria-label")||b.getAttribute("aria-labelledby")?.split(/\s+/).slice(0,4)
       .map(id=>b.getRootNode().getElementById(id)?.textContent).join(" ").trim()||b.title||
       b.getAttribute("data-tooltip-text")||b.getAttribute("data-title")||
       b.querySelector("svg title")?.textContent||
       (b.textContent.length<50?b.textContent:"");
      // Some players append current quality, shortcuts or both to the gear label.
      const gear=label.normalize("NFC").replace(/[\u200c\u200d\u200e\u200f]/gu,"").trim()
       .replace(/\s*(?:\([a-z]\)|\[[a-z]\])$/iu,"")
       .replace(/(?:\s*[,·:–-]\s*|\s+)(?:HD|SD|UHD|4K|8K|(?:360|480|720|1080|1440|2160)p(?:60)?)(?:\s+HD)?$/iu,"").trim();
      return /^(?:more |player |video |playback )?(?:settings|options|सेटिंग्स|సెట్టింగులు|సెట్టింగ్స్|సెట్టింగ్లు|அமைப்புகள்|ಸೆಟ್ಟಿಂಗ್ಗಳು|ക്രമീകരണങ്ങൾ|সেটিংস|configuración|paramètres|einstellungen|設定|设置|설정|impostazioni|configurações|instellingen|ayarlar|الإعدادات|настройки|การตั้งค่า|ustawienia|pengaturan|cài đặt|सेटिंग|सेटिङहरू|تنظیمات|הגדרות|налаштування|ρυθμίσεις|inställningar|indstillinger|innstillinger|asetukset|nastavení|beállítások|tetapan|設置|ajustes)$/iu.test(gear)||
       (b.matches(gearHint)&&!!b.closest(railSelector))||
       b.matches('.art-control-setting,.dplayer-setting > .dplayer-setting-icon,media-settings-menu-button,[data-plyr="settings"],.vjs-settings-button,.shaka-settings-menu-button,.shaka-overflow-menu-button,[data-nosp-settings]')
     });
     if(candidates.length===1)return candidates[0];
     if(candidates.length>1)return null;
     // Some players expose only an audio/subtitle picker. Keep it as a
     // secondary anchor while checking ancestors for an actual Settings gear.
     const captions=buttons.filter(b=>b.matches(captionHint)&&!!b.closest(railSelector));
     if(captions.length===1){alternative=captions[0];continue}
     const fallback=buttons.find(b=>b.matches('.vjs-control-bar > .vjs-picture-in-picture-control'))||
       buttons.find(b=>b.matches('xg-right-grid > xg-icon.xgplayer-fullscreen,media-control-bar > media-fullscreen-button,.vjs-control-bar > .vjs-fullscreen-control,.plyr__controls > [data-plyr="fullscreen"],.shaka-controls-button-panel > .shaka-fullscreen-button'));
     if(fallback&&!alternative)alternative=fallback
    }
    return alternative
   }
   function position(area,full){
    if((anchor&&(!anchor.isConnected||!usable(anchor)))||win.performance.now()>=checkAt){
     anchor=settings(area);ownerSlot=!!anchor&&reserved(anchor);checkAt=win.performance.now()+800
    }
    const holder=ownerSlot&&anchor&&reserved(anchor);
    if(ownerSlot&&!holder){anchor=null;ownerSlot=false;checkAt=0}
    const box=anchor?.getBoundingClientRect();
    let owner=anchor;
    while(full&&owner&&!full.contains(owner))owner=owner.getRootNode()?.host;
    const use=area.width>=265&&area.height>=145&&box&&box.width>=20&&box.height>=20&&box.left>=area.left-2&&box.right<=area.right+3&&
     inBand(anchor,box,area)&&(!full||owner)&&
     (!holder||box.width>=32&&box.height>=32&&box.width<=72&&box.height<=72);
    const side=use?Math.min(52,holder?box.width:52,Math.max(32,box.height)):40;
    Object.assign(dock.style,{width:side+"px",height:side+"px",position:use?"relative":"absolute",right:use?"auto":"14px",bottom:use?"auto":"56px",alignSelf:"center"});
    const focused=slot.activeElement===opener;
    if(use&&holder){
     if(dock.parentNode!==anchor)anchor.append(dock)
    }else if(use){
     // Never put the extension inside a menu trigger. Vidstack binds its
     // tooltip and keyboard interactions to the first child of that wrapper.
     const sibling=siblingFor(anchor);
     const order=win.getComputedStyle(sibling).order;
     if(dock.style.order!==order)dock.style.order=order;
     if(dock.nextSibling!==sibling)sibling.before(dock)
    }else if(dock.parentNode!==shadow)shadow.append(dock);
    if(focused&&slot.activeElement!==opener&&dock.isConnected)opener.focus({preventScroll:true});
    const edge=dock.getBoundingClientRect();
    bar.style.right=Math.max(6,Math.min(area.width-255,area.right-edge.right))+"px";
    const above=edge.top-area.top>=65;
    bar.style.top=above?"auto":Math.max(6,edge.bottom-area.top+7)+"px";
    bar.style.bottom=above?Math.max(54,area.bottom-edge.top+7)+"px":"auto";
   }
   let action="";
   const button=(label,name,command)=>{
    const el=doc.createElement("button");
    el.type="button";el.textContent=label;el.title=name;el.setAttribute("aria-label",name);
    css(el,safe+"background:transparent;border-radius:8px;min-width:38px;height:38px;padding:0 7px;cursor:pointer;outline-offset:-2px");
    const focus=()=>el.style.outline="2px solid #94f6d0",blur=()=>el.style.outline="";
    el.onfocus=el.onmouseenter=focus;el.onblur=el.onmouseleave=blur;
    el.onclick=e=>{if(e.isTrusted){e.stopPropagation();action=command}};
    bar.append(el);return el
   };
   const toggle=button("NoSpoil CC","Show NoSpoil captions","toggle");
   const minus=button("−0.5","Show captions half a second earlier","earlier");
   const plus=button("+0.5","Show captions half a second later","later");
   button("×","Close NoSpoil controls","close");
   // Empty inline spans still paint their padded background over the video.
   function renderCue(value){
    if(text.textContent!==value)text.textContent=value;
    const hidden=!value;
    if(text.hidden!==hidden)text.hidden=hidden
   }
   const clear=()=>renderCue("");
   const cancel=e=>{if(e.isTrusted&&e.key==="Escape"&&open){e.stopPropagation();expand(false)}
    if(e.isTrusted&&e.altKey&&e.key.toLowerCase()==="o"){clear();action="hide"}};
   const stale=()=>{
    const tracks=Array.from(v.textTracks);
    return v.seeking||v.mediaKeys||v.ended||tracks.some(t=>["subtitles","captions"].includes(t.kind)&&t.mode==="showing")
   };
   const stop=()=>{
    changes.disconnect();win.clearTimeout(s.timer);dock.remove();host.remove();clear();
    win.removeEventListener("keydown",cancel,true);
    for(const event of ["seeking","emptied","ended","encrypted"])v.removeEventListener(event,clear);
    v.textTracks.removeEventListener("change",clear);
    s.host=s.dispose=s.update=null
   };
   s.host=host;s.dispose=stop;
   win.addEventListener("keydown",cancel,true);
   for(const event of ["seeking","emptied","ended","encrypted"])v.addEventListener(event,clear);
   v.textTracks.addEventListener("change",clear);
   s.update=info=>{
    win.clearTimeout(s.timer);s.timer=win.setTimeout(stop,1200);
    const frame=v.getBoundingClientRect(),full=doc.fullscreenElement;
    const target=full&&full!==v&&full.contains(v)?full:doc.documentElement;
    // In fullscreen the toolbar can span the wrapper even when the video is letterboxed.
    const area=target===full?full.getBoundingClientRect():frame;
    if(host.parentNode!==target)target.append(host);
    Object.assign(host.style,{display:full===v||frame.width<265||frame.height<145?"none":"block",
        left:area.left+"px",top:area.top+"px",width:area.width+"px",height:area.height+"px"});
    Object.assign(line.style,{left:frame.left-area.left+frame.width*.05+"px",
     right:area.right-frame.right+frame.width*.05+"px",bottom:area.bottom-frame.bottom+frame.height*.19+"px"});
    position(area,full);
    opener.style.color=info.visible?"#91edcb":"white";
    const ready=info.ready&&!stale();
    toggle.disabled=minus.disabled=plus.disabled=!ready;
    bar.style.opacity=ready?"1":".78";
    toggle.setAttribute("aria-pressed",String(info.visible&&ready));
    toggle.setAttribute("aria-label",ready?(info.visible?"Hide":"Show")+" NoSpoil captions":"Load a track in NoSpoil");
    toggle.style.background=info.visible&&ready?"#91edcb":"transparent";
    toggle.style.color=info.visible&&ready?"#101920":"white";
    const command=action;action="";
    renderCue(ready&&info.visible&&!command&&Math.abs(info.at-v.currentTime)<.45&&v.currentTime>=info.from&&v.currentTime<info.until?info.text:"");
    return command
   }
  }
  return s.update(data)
 }

 if(location.origin!==origin)return null;
 function releaseSession(s){
  if(!s)return;
  s.meter?.stop();
  if(s.replacing)s.video.dispatchEvent(new Event("nosp:restore"));
  s.dispose?.()
 }
 if(op==="stop"){if(globalThis.__nosp?.id===id){releaseSession(globalThis.__nosp);delete globalThis.__nosp}return null}
 // Search ordinary player surfaces once. Poll only the chosen element.
 // Browsers keep closed components and cross-origin documents inaccessible.
 if(op==="attach"){
  const pending=[document],videos=[];
  let roots=0, nodes=0;
  while(pending.length){
   if(++roots>64)return null;
   const root=pending.pop();
   const walker=document.createTreeWalker(root,NodeFilter.SHOW_ELEMENT);
   let el;
   while((el=walker.nextNode())){
    if(++nodes>50000)return null;
    if(el.localName==="video"&&el.currentSrc&&!el.ended)videos.push(el);
    if(el.shadowRoot)pending.push(el.shadowRoot);
    if(el.localName==="iframe"){
     try{
      const child=el.contentDocument;
      if(child&&child.location.origin===origin)pending.push(child)
     }catch{/* Unavailable embedded player. */}
    }
   }
  }
  const active=videos.filter(v=>!v.paused);
  const choices=videos.length===1?videos:active;
  if(choices.length!==1)return null;
  const video=choices[0],doc=video.ownerDocument;
  if(video.mediaKeys||!Number.isFinite(video.duration)||video.duration<=0)return null;
  releaseSession(globalThis.__nosp);
  const fields=movieFields(document,video);
  if(doc!==document){
   const nested=movieFields(doc,video),unchanged=fields.now;
   fields.now=()=>unchanged()&&nested.now();
   if(nested.titles.length&&(!fields.titles.length||nested.kind<fields.kind))fields.titles=nested.titles
  }
  globalThis.__nosp={id,video,doc,fields,frame:doc.location.href,frameTitle:doc.title,url:location.href,src:video.currentSrc,title:document.title};
 }
 const s=globalThis.__nosp,v=s?.video;
 if(!v||s.id!==id||!s.fields.now()||!v.isConnected||s.url!==location.href||s.src!==v.currentSrc||s.title!==document.title||
    s.doc!==v.ownerDocument||s.doc.location?.href!==s.frame||s.frameTitle!==s.doc.title||s.doc.defaultView?.document!==s.doc||
    v.mediaKeys||!v.currentSrc||!Number.isFinite(v.duration)||v.duration<=0||!Number.isFinite(v.currentTime))return null;
 const tracks=Array.from(v.textTracks).filter(t=>["captions","subtitles"].includes(t.kind));
 if(op==="track"){
  const eligible=tracks.filter(t=>(t.language.toLowerCase()===language.toLowerCase()||(!language.includes("-")&&t.language.toLowerCase().split("-")[0]===language))&&t.mode!=="disabled"&&t.cues?.length);
  if(eligible.length!==1||eligible[0].cues.length>8000)return {unavailable:true};
  const entries=[];let size=0;
  for(const c of eligible[0].cues){
   if(typeof c.text!=="string"||!isFinite(c.startTime)||!isFinite(c.endTime)||c.startTime<0||c.endTime<=c.startTime||
      !c.text.trim()||/[\r\n]\s*[\r\n]/.test(c.text)||c.text.includes("-->")||(size+=c.text.length)>600000)return {unavailable:true};
   entries.push([c.startTime,c.endTime,c.text])
  }
  return {entries}
 }
 const handoff=v.getAttribute("data-nosp-handoff")==="1";
 const audio=op==="clock"?meter(s,audioRequest):null;
 let rejected=false;
 if(op==="clock"){
  const active=handoff&&display?.swap&&display.visible&&display.ready&&!v.seeking&&
   !s.doc.hidden&&v.getBoundingClientRect().width>=265&&v.getBoundingClientRect().height>=145;
  if(active){
   const event=new Event(s.replacing?"nosp:renew":"nosp:replace",{cancelable:true});
   s.replacing=!v.dispatchEvent(event);
   rejected=!s.replacing
  }else if(s.replacing){
   s.replacing=false;v.dispatchEvent(new Event("nosp:restore"));rejected=true
  }
 }
 const command=op==="clock"?playerControls(s,display):null;
 return {command,handoff,rejected,audio,audioRequest,metadata:op==="attach"?s.fields.titles:undefined,time:v.currentTime,duration:v.duration,paused:v.paused,seeking:v.seeking,showing:tracks.some(t=>t.mode==="showing"),title:op==="attach"?document.title.slice(0,301):undefined}
}
let documentId="",connection="",originAtAttach="";
async function probe(op){
 const expected=connection;
 const delay=(Number($("offset").value)||0)/1000;
 const display=op==="clock"&&$("inlineBar").checked?{
  ready:!!raw,swap:$("swap").checked,visible,text:$("caption").textContent.slice(0,3000),at:clock,
  from:correction.movie(intervalStart/1e6)+delay,until:Number.isFinite(intervalEnd)?correction.movie(intervalEnd/1e6)+delay:0
 }:null;
 const target=documentId?{tabId,documentIds:[documentId]}:{tabId};
 const [record]=await chrome.scripting.executeScript({target,func:sample,args:[op,connection,$("language").value,originAtAttach,display,listening?audioJob:0]});
 if(op==="stop")return;
 if(expected!==connection||!record?.result||!record.documentId)throw Error("Clock unavailable or episode changed.");
 if(op==="attach")documentId=record.documentId;
 return record.result
}
// Never paint a stale sample if polling is suspended or an old document replies late.
function apply(r){
 probeTime=performance.now();
 $("liveTools").hidden=!linked;
 $("swapOption").hidden=!(r.handoff&&raw&&$("inlineBar").checked&&(r.showing||$("swap").checked));
 if(r.rejected||!r.handoff||!$("inlineBar").checked)$("swap").checked=false;
 if(listening&&r.audioRequest===audioJob&&r.audio){
  if(r.audio.error){
   resetAudio();say("estimate","Player audio unavailable. Use a local WAV or run at normal speed.")
  }else if(r.audio.levels){
   resetAudio();suggest(r.audio.levels,r.audio.first);
   if($("autoLevels").checked&&proposed!==null)$("acceptDelay").click()
  }else say("estimate","Comparing audio · "+r.audio.seconds+" / 40 s. Keep playing at normal speed.")
 }
 if(r.command==="close")$("inlineBar").checked=false;
 if(r.command==="hide"){hide();$("offset").value=0}
 if(r.command==="toggle"&&!r.showing&&!r.seeking)$("show").click();
 if(r.command==="earlier")shift(-500);
 if(r.command==="later")shift(500);
 if(duration&&Math.abs(duration-r.duration)>1)throw Error("Edition changed.");
 duration=r.duration;clock=r.time;native=r.showing||r.seeking;$("show").disabled=!raw||native;
 say("state",r.seeking?"Seeking":r.paused?"Paused":"Following tab");
 say("notice",r.showing?"Player captions visible. Companion paused. Switch off CC in the player to use this track.":"Player stays in control. Alt+O hides captions.");
 paint()
}
setInterval(()=>{
 if(linked&&performance.now()-probeTime>2000)detach("Clock stopped responding. Original player unchanged.")
},500);
async function poll(id){
 if(generation!==id||!linked)return;
 try{
  const started=performance.now();
  const r=await probe("clock");if(generation!==id)return;
  if(performance.now()-started>2000)throw Error("Old sample");
  apply(r);setTimeout(()=>poll(id),!r.paused&&visible&&$("inlineBar").checked?24:100)
 }catch{if(generation===id)detach("Connection ended. Check the edition and reconnect.")}
}
async function connectPlayer(expectedTab=null){
 if(!$("authorized").checked){say("notice","Confirm permission first.");return}
 const g=++generation;
 tabSelection=null;resetResults();
 $("connect").disabled=true;
 try{
  const tab=await chrome.tabs.get(tabId);
  if(expectedTab&&(tab.url!==expectedTab.url||tab.title!==expectedTab.title))throw Error();
  const url=new URL(tab.url);
  if(!["http:","https:"].includes(url.protocol)||platforms.route(url).independent)throw Error();
  if(g!==generation)return;originAtAttach=url.origin;connection=crypto.randomUUID();documentId="";
  const r=await probe("attach");
  if(g!==generation)return;
  base=null;clearTrack();linked=true;$("manualRate").disabled=true;$("native").disabled=false;$("play").disabled=true;
  const titles=Array.from(new Set((r.metadata?.length?r.metadata:[r.title]).map(movieTitle)));
  useDetectedTitle(titles.length===1?(r.metadata?.[0]??r.title):"");$("rights").checked=false;resetResults();apply(r);poll(g);$("quick").disabled=true;if($("auto").checked)automatic()
 }catch{if(g===generation)detach("No authorized video clock. Use a manual title and start time.")}
}
$("connect").onclick=()=>connectPlayer();
function stamp(s){
 const n=Math.round(s*1000),pad=n=>String(n).padStart(2,"0");
 return pad(Math.floor(n/3600000))+":"+pad(Math.floor(n/60000)%60)+":"+pad(Math.floor(n/1000)%60)+","+String(n%1000).padStart(3,"0")
}
// Only retry spelling variants of a clock or separator, never infer a time,
// renumber cues, change their order, discard dialogue or repair WebVTT.
// Some incomplete translations leave empty, numbered time slots.
// Restrict recovery to interior gaps in a consistently numbered SRT.
// Only the separate display copy changes. Preserve original bytes for Save.
function translationGaps(text){
 if(text.length>2097152)return null;
 const blocks=text.replace(/^\ufeff/u,"").replace(/\r\n?/gu,"\n").trim().split(/\n(?:[ \t]*\n)+/u);
 if(blocks.length<3||blocks.length>50000)return null;
 const keep=[];
 const seconds=([h,m,s,ms])=>((Number(h)*60+Number(m))*60+Number(s))*1000+Number(ms);
 let last=0;
 for(let i=0;i<blocks.length;i++){
  const [id,line,...body]=blocks[i].split("\n");
  if(id!==String(i+1)||!line)return null;
  const m=/^(\d\d):([0-5]\d):([0-5]\d),(\d{3}) --> (\d\d):([0-5]\d):([0-5]\d),(\d{3})$/u.exec(line);
  if(!m||seconds(m.slice(1))<last||seconds(m.slice(1))>=seconds(m.slice(5)))return null;
  last=seconds(m.slice(5));
  if(body.length)keep.push(blocks[i]);
  else if(!i||i===blocks.length-1)return null;
 }
 const gaps=blocks.length-keep.length;
 return gaps&&gaps*10<=blocks.length?{text:keep.join("\n\n")+"\n",gaps}:null
}
function compatibleSrt(text){
 if(text.length>2097152||/^\s*(?:WEBVTT|\[Script Info\])/u.test(text))return null;
 let lines=text.replace(/^\s*\ufeff/u,"").split(/\r\n?|\n/u);
 if(lines.length>150000)return null;
 // Some publishers double every line ending including the gap between blocks.
 if(lines.length>=5&&lines[0].trim()&&lines.every((x,i)=>!i||!x.trim()||!lines[i-1].trim())){
  const compact=[];
  let gap=0;
  for(const line of lines){
   if(!line.trim()){gap++;continue}
   if(gap>=2)compact.push("");
   compact.push(line);gap=0
  }
  lines=compact
 }
 const timing=/^\s*(\d{1,5}:\d{2}:\d{2}(?:[.,]\d{1,3})?)\s*(?:-->|->|–>|→)\s*(\d{1,5}:\d{2}:\d{2}(?:[.,]\d{1,3})?)\s*$/u;
 const clock=value=>{
  const [h,m,s]=value.split(":"),[sec,ms=""]=s.split(/[.,]/u);
  return h.padStart(2,"0")+":"+m+":"+sec+","+ms.padEnd(3,"0")
 };
 let first=true,count=0,number=false;
 for(let i=0;i<lines.length;i++){
  const line=lines[i];
  if(!line.trim()){first=true;number=false;continue}
  if(first&&!number&&/^\s*\d+\s*$/u.test(line)){number=true;continue}
  const parts=timing.exec(line.replace(/([,.]\d{3})\.\s*$/u,"$1"));
  if(!first){if(parts)return null;continue}
  if(!parts)return null;
  lines[i]=clock(parts[1])+" --> "+clock(parts[2]);
  // A single blank between a clock and a non-numeric caption can be a
  // doubled newline. Never borrow another cue's identifier or timing.
  if(i+2<lines.length&&!lines[i+1].trim()&&lines[i+2].trim()&&
     !/^\s*\d+\s*$/u.test(lines[i+2])&&!timing.test(lines[i+2])&&!lines[i+2].includes("-->")){
    lines[i+1]=null;i++
  }
  first=false;count++
 }
 const revised=lines.filter(x=>x!==null).join("\n");
 return count&&revised!==text?revised:null
}
function decodeTrack(data,selected){
 if(typeof data==="string")return {text:data,converted:false};
 if(!(data instanceof Uint8Array)||data.length>8388608)throw Error("Invalid input");
 const decode=encoding=>new TextDecoder(encoding,{fatal:true,ignoreBOM:true}).decode(data);
 try{return {text:decode("utf-8"),converted:false}}
 catch{
  const bom=data[0]===255&&data[1]===254?"utf-16le":data[0]===254&&data[1]===255?"utf-16be":"";
  if(!bom&&!selected)throw Error("encoding_review");
  return {text:decode(bom||selected),converted:true}
 }
}
async function loadText(promise,guard=null,onlineMatch=false,encoding=""){
 clearTrack();const seq=loadId;
 let worker,timeout;
 const stale=()=>seq!==loadId||(guard!=null&&guard!==selection);
 try{
  const data=await promise;
  if(stale())return;
  const {text,converted}=decodeTrack(data,encoding);
  if(!text||new TextEncoder().encode(text).length>8388608)throw Error();
  const url=typeof workerCode==="string"?URL.createObjectURL(new Blob([workerCode],{type:"text/javascript"})):"engine.js";
  worker=new Worker(url);
  if(url.startsWith("blob:"))URL.revokeObjectURL(url);
  const parse=source=>new Promise((resolve,reject)=>{
   worker.onmessage=e=>{clearTimeout(timeout);resolve(e.data.result)};
   worker.onerror=reject;
   timeout=setTimeout(reject,12000);worker.postMessage({id:1,request:{source,export:false}})
  });
  let result=await parse(text),retry=null,gaps=0;
  if(stale())return;
  if(!result?.track?.cues?.length){
   const partial=translationGaps(text);
   gaps=partial?.gaps||0;
   retry=partial?.text||compatibleSrt(text);
   if(retry)result=await parse(retry)
  }
  if(stale())return;
  if(!result?.track?.cues?.length)throw Error(result?.error||"invalid");
  cues=result.track.cues;let end=0;
  prefix=cues.map(c=>end=Math.max(c.end,end));
  if(remote?.duration&&end>remote.duration*1e6+30000000)throw Error();
  if(duration&&(end>duration*1e6+2000000||onlineMatch&&end<duration*700000))throw Error();
  raw=data;vtt=result.track.vtt;$("sendTrack").disabled=$("save").disabled=false;$("show").disabled=native;
  adjusted=retry||(converted?text:"");
  $("saveCopy").hidden=!adjusted;
  const method=(converted?" Converted to UTF-8.":"")+(gaps?" Incomplete translation. Empty slots skipped in display copy · "+gaps+".":retry?" Standardized SRT separators for display.":"");
  say("info",cues.length+" cues · ends at "+(end/1e6).toFixed(1)+" s."+method+" Confirm edition before showing.")
  syncPanel();checkDialogue(retry||text);
  autoFollow();
  if(linked&&$("autoLevels").checked&&!listening)$("listen").click()
 }catch(e){
  if(!stale()){
   clearTrack();
   const problem=/^(?:bad_input|bad_line|timing_conflict):(\d{1,6})$/u.exec(e.message);
   say("info",problem?"No usable track. Check text and timing near cue "+problem[1]+".":e.message==="encoding_review"?"Choose a fallback encoding and load the file again.":"No usable track or duration mismatch. Try another edition or a local SRT.")
  }
 }finally{clearTimeout(timeout);worker?.terminate()}
}
$("native").onclick=async()=>{
 const id=generation,token=selection;
 try{
  const r=await probe("track");if(id!==generation||token!==selection)return;
  if(!r.entries){say("info","No single readable track in this language. Search below or use a file.");return}
  resetResults();loadText(r.entries.map(([a,b,t],i)=>(i+1)+"\n"+stamp(a)+" --> "+stamp(b)+"\n"+t+"\n\n").join(""))
 }catch{if(id===generation&&token===selection)detach("Track unavailable. Use the manual clock.")}
};
$("file").onchange=()=>{
 const file=$("file").files[0];if(!file)return;resetResults();
 if(file.size>8388608){clearTrack();say("info","File exceeds 8 MiB.");return}
 loadText(file.arrayBuffer().then(data=>new Uint8Array(data)),null,false,$("fallback").value)
};
function saveTrack(bytes,name){
 if(!raw||!bytes)return;
 const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([bytes],{type:"application/octet-stream"}));
 a.download=name+(vtt?".vtt":".srt");a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000)
};


$("save").onclick=()=>saveTrack(raw,"original");
$("saveCopy").onclick=()=>saveTrack(adjusted,"compatible");
function invalidate(){
 network.abort();network=new AbortController();return ++selection
}
function resetResults(){
 invalidate();$("results").replaceChildren();$("search").disabled=false;
 say("log","Choose a source and confirm the title. Free search checks multiple public catalogs.")
}
for(const name of ["query","language","source","rights"])$(name).oninput=resetResults;
$("query").addEventListener("input",()=>{qualifiedTitle=""});
if(finder)for(const field of ["query","source","rights"])$(field).addEventListener("input",clearTrack);
$("language").onchange=()=>{if(remote?.youtube)dropClock("Reconnect this video to use the new speech language.");clearTrack();if((linked||tabSelection)&&$("auto").checked)automatic()};
$("auto").onchange=()=>{resetResults();if((linked||tabSelection)&&$("auto").checked)automatic()};
$("find").onclick=()=>{if(!$("rights").checked||!$("query").value.trim()){say("log","Enter a title and confirm sharing first.");return}automatic(true)};
async function publicBytes(url,archive=false){
 const res=await fetch(url,{credentials:"omit",referrerPolicy:"no-referrer",redirect:archive?"follow":"error",cache:"no-store",
  headers:archive?{}:{"Api-User-Agent":"NoSpoil/0.8.1 (local subtitle companion)"},signal:AbortSignal.any([network.signal,AbortSignal.timeout(15000)])});
 if(!res.ok)throw Error("Source unavailable. Check limits or select a different source.");
 const reader=res.body.getReader(),chunks=[];let size=0;
 while(true){
  const {done,value}=await reader.read();if(done)break;
  if((size+=value.length)>2097152){await reader.cancel();throw Error("Response too large.")}
  chunks.push(value)
 }
 return new Uint8Array(await new Blob(chunks).arrayBuffer())
}
async function publicText(url,archive=false){
 return new TextDecoder("utf-8",{fatal:true}).decode(await publicBytes(url,archive))
}
async function archiveLookup({title,language,id}){
 const base="https://archive.org";
 const q=title.replace(/[^\p{L}\p{M}\p{N} '.-]/gu," ").trim();
 if(!q)throw Error("Check the title.");
 if(!id){
  const args=new URLSearchParams({q:'mediatype:movies AND title:"'+q+'" AND licenseurl:* AND format:"SubRip"',rows:8,output:"json"});
  for(const field of ["identifier","title","licenseurl"])args.append("fl[]",field);
  const docs=JSON.parse(await publicText(base+"/advancedsearch.php?"+args,true)).response.docs;
  return {choices:docs.filter(d=>/^[a-z0-9_][a-z0-9_.-]{0,119}$/i.test(d.identifier)&&
   /^https?:\/\/creativecommons\.org\/(licenses\/by(-sa)?\/|publicdomain\/)/.test(d.licenseurl)).map(d=>({
    id:d.identifier,title:String(d.title),label:String(d.title).slice(0,160)+" · check language",page:base+"/details/"+d.identifier}))}
 }
 if(!/^[a-z0-9_][a-z0-9_.-]{0,119}$/i.test(id))throw Error("Check the edition.");
 const item=JSON.parse(await publicText(base+"/metadata/"+id,true));
 if(item.is_dark||item.metadata["access-restricted-item"]||item.metadata.identifier!==id||
    !/^https?:\/\/creativecommons\.org\/(licenses\/by(-sa)?\/|publicdomain\/)/.test(item.metadata.licenseurl))throw Error("Access or license unclear.");
 const files=item.files.filter(f=>!f.private&&Number(f.size)<=800000&&/^[^/\\]{1,220}\.srt$/i.test(f.name));
 let wanted=files.filter(f=>new RegExp("[_.-]"+language+"[.]srt$","i").test(f.name));
 if(!wanted.length&&files.length===1&&[language.toLowerCase(),...({te:["tel","telugu"],en:["eng","english"],es:["spa","spanish"],fr:["fra","french"],de:["deu","german"],hi:["hin","hindi"]}[language]||[])].includes(String(item.metadata.language).toLowerCase()))wanted=files;
 if(wanted.length!==1)throw Error("Language or edition unclear. Select a different item.");
 return {track:await publicBytes(base+"/download/"+id+"/"+encodeURIComponent(wanted[0].name),true)}
}
async function commons(message){
 const {title,language,id}=message;
 const q=title.replace(/[^\p{L}\p{M}\p{N} '.-]/gu," ").trim();
 if(!q)throw Error("Check the title.");
 const args=id?{pageids:id,prop:"revisions",rvslots:"main",rvprop:"content"}:
  {list:"search",srnamespace:102,srsearch:q+" intitle:"+language+".srt",srprop:"size",srlimit:12};
 const url="https://commons.wikimedia.org/w/api.php?"+new URLSearchParams({...args,origin:"*",action:"query",format:"json",formatversion:2});
 const body=JSON.parse(await publicText(url)).query;
 const matches=p=>p.ns===102&&p.title.toLowerCase().endsWith("."+language.toLowerCase()+".srt")&&
   p.title.replaceAll("_"," ").toLowerCase().includes(q.toLowerCase());
 if(id){
  const p=body.pages[0];
  if(!matches(p)||String(p.pageid)!==id)throw Error("Selection changed.");
  return {track:p.revisions[0].slots.main.content}
 }
 return {choices:body.search.filter(matches).slice(0,8).map(p=>({id:String(p.pageid),title:p.title.slice(10,-(language.length+5)).replace(/\.(webm|mp4|ogv|ogg)$/i,""),label:p.title.slice(10,190),
   page:"https://commons.wikimedia.org/wiki/"+encodeURIComponent(p.title)}))}
}
async function tsdb({title,language,id}){
 const home="https://api.thesubtitledb.org";
 if(id){
  if(!/^\/get\/[a-zA-Z0-9_-]{4,128}$/.test(id))throw Error("File link unavailable.");
  return {track:await publicBytes(home+id+"?client=NoSpoil",true)}
 }
 const parts=title.match(/^(.*?)(?:\s+S(\d{1,3})E(\d{1,4}))?$/i);
 const query=parts[1].trim(), imdb=/^tt\d{5,12}$/i.test(query);
 const args=new URLSearchParams({lang:language,format:"srt",limit:40});
 if(!imdb)args.set("q",query===qualifiedTitle?query.replace(/\s+(?:19|20)\d\d$/u,""):query);
 const route=(imdb?"by-imdb/"+query.toLowerCase():"by-title")+(parts[2]?"/season/"+Number(parts[2])+"/episode/"+Number(parts[3]):"");
 const result=JSON.parse(await publicText(home+"/v1/"+route+"?"+args,true));
 const name=[result.title?.name,result.title?.year,result.title?.imdb].filter(Boolean).join(" · ");
 return {choices:(result.subtitles?.items||[]).filter(x=>x.language===language&&x.format==="srt"&&x.bytes<=2097152&&/^https:\/\/api\.thesubtitledb\.org\/get\/[a-z0-9_-]{4,128}$/i.test(x.download_url)).map(x=>({
   title:result.title?.name,imdb:result.title?.imdb,year:result.title?.year,seconds:x.duration_s,ai:x.ai_transcribed,release:x.release_name,episode:Boolean(parts[2]),id:new URL(x.download_url).pathname,label:[name,x.release_name,x.hearing_impaired?"SDH":"",x.ai_transcribed?"AI transcript":"",x.cues+" cues",x.duration_s+" s"].filter(Boolean).join(" · ").slice(0,230),page:"https://thesubtitledb.org/"
 }))}
}
const publicSources=["tsdb","commons","archive","blender","nasa"];
const normalizeTitle=s=>String(s||"").normalize("NFC").toLowerCase().replace(/[^\p{L}\p{M}\p{N}]+/gu," ").trim();
function blenderFiles({title,language}){
 const key=normalizeTitle(title),lang=language.toLowerCase();
 const files=[];
 if(["sintel","sintel 2010","tt1727587"].includes(key)&&"en es fr de nl it pt pl ru".split(" ").includes(lang))
  files.push({id:"https://durian.blender.org/wp-content/content/subtitles/sintel_"+lang+".srt",title:"Sintel",imdb:"tt1727587",year:2010,label:"Sintel · 2010 · "+lang,page:"https://durian.blender.org/wp-content/content/download.html"});
 const code={en:"en",de:"de",es:"es",fr:"fr-orig",it:"it",nl:"nl",no:"no",ru:"ru",zh:"CH","zh-hans":"CH","zh-hant":"CH-traditional",cs:"CZ",hr:"Croatian",da:"Dansk",el:"GK",he:"HE",hu:"HU",id:"Indonesian",ja:"JP",pl:"PL-please-review",pt:"PT-PT","pt-br":"PT-BR",fa:"Persian"}[lang];
 if(["tears of steel","tears of steel 2012"].includes(key)&&code)
  files.push({id:"https://download.blender.org/demo/movies/ToS/subtitles/TOS-"+code+".srt",title:"Tears of Steel",year:2012,label:"Tears of Steel · 2012 · "+code,page:"https://download.blender.org/demo/movies/ToS/subtitles/"});
 return files
}
async function nasa({title,language,id}){
 if(language!=="en")return {choices:[]};
 if(id){
  const u=new URL(id);
  if(u.origin!=="https://images-assets.nasa.gov"||!u.pathname.startsWith("/video/")||!/\.(vtt|srt)$/i.test(u.pathname))throw Error("Unexpected file host.");
  const track=await publicBytes(u.href,true);
  if(track.length<90&&new TextDecoder().decode(track).includes("-->"))throw Error("No useful captions in this NASA record.");
  return {track}
 }
 const query=new URLSearchParams({title,media_type:"video",page_size:12});
 const body=JSON.parse(await publicText("https://images-api.nasa.gov/search?"+query,true));
 return {choices:body.collection.items.flatMap(row=>{
  const data=row.data[0],file=row.links?.find(l=>l.rel==="captions"&&/^https:\/\/images-assets\.nasa\.gov\/video\/.+\.(vtt|srt)$/i.test(l.href));
  if(!file||!data.title)return [];
  return [{id:file.href,title:data.title,label:data.title+" · "+String(data.date_created||"").slice(0,4),page:"https://images.nasa.gov/details/"+encodeURIComponent(data.nasa_id)}]
 })}
}
async function request(msg,token,automatic=false){
 if(msg.source==="commons")return commons(msg);
 if(msg.source==="tsdb")return tsdb(msg);
 if(broker&&(msg.source!=="blender"||msg.id)){
  if(automatic&&!publicSources.includes(msg.source))throw Error("Choose a keyed provider manually.");
  const response=await fetch("catalog",{method:"POST",redirect:"error",credentials:"omit",cache:"no-store",
   headers:{"Content-Type":"application/json"},body:JSON.stringify(msg),
   signal:AbortSignal.any([network.signal,AbortSignal.timeout(35000)])});
  if(!response.ok)throw Error("Restart the local catalog helper.");
  const result=await response.json();
  if(result.error)throw Error("Source response · "+result.error.replaceAll("_"," "));
  return result
 }
 if(fileGrants[msg.source]){
  if(msg.id){
   const host=msg.source==="blender"?new URL(msg.id).origin+"/*":fileGrants[msg.source][0];
   const grant={origins:[host]};
   if(!fileGrants[msg.source].includes(host))throw Error("Check source.");
   const ok=!canGrant||(automatic?await chrome.permissions.contains(grant):await chrome.permissions.request(grant));
   if(!ok)throw Error("Choose Load to grant access to this file host.");
  }
  if(token!==selection)throw Error("Selection changed.");
  if(msg.source==="archive")return archiveLookup(msg);
  if(msg.source==="nasa")return nasa(msg);
  const choices=blenderFiles(msg);
  if(!msg.id)return {choices};
  if(!choices.some(x=>x.id===msg.id))throw Error("Selection changed.");
  return {track:await publicBytes(msg.id,true)}
 }
 if(automatic||finder&&!canGrant)throw Error("Choose a keyed provider in Companion.");
 if(!await chrome.permissions.request({permissions:["nativeMessaging"]}))throw Error("Local helper permission declined.");
 if(token!==selection)throw Error("Selection changed.");
 try{
  const r=await chrome.runtime.sendNativeMessage("org.nospoil.captions",msg);
  if(r.error)throw Error("Source response · "+r.error.replaceAll("_"," "));
  return r
 }catch(e){
  if(e.message.startsWith("Source response"))throw e;
  throw Error("Install the NoSpoil subtitle helper or select a public catalog or a local file.")
 }
}
function candidateScore(item,query){
 const ep=query.match(/\s+S(\d{1,3})E(\d{1,4})$/i);
 if(Boolean(ep)!==Boolean(item.episode))return -1;
 const base=ep?query.slice(0,-ep[0].length):query;
 const q=normalizeTitle(base),name=normalizeTitle(item.title);
 const exactId=/^tt\d+$/.test(q)&&q===item.imdb;
 if(!q||!exactId&&q!==name&&(!item.year||q!==name+" "+item.year))return -1;
 const number=Number(item.seconds);
 if(duration&&number>duration+2)return -1;
 if(duration&&number>0&&number<duration*.70)return -1;
 return (exactId?100:50)+(item.source==="blender"?20:0)+(item.ai?-5:0)+(duration&&number?15*number/duration:0)
}
function nativeText(entries){
 return entries.map(([a,b,t],i)=>(i+1)+"\n"+stamp(a)+" --> "+stamp(b)+"\n"+t+"\n\n").join("")
}
async function automatic(manual=false){
 clearTrack();
 const token=invalidate();
 if(linked){
  try{
   const r=await probe("track");if(token!==selection)return;
   if(r.entries){
    await loadText(nativeText(r.entries),token);if(token!==selection)return;
    if(raw){say("log","Loaded the player’s "+$("language").value+" track locally. No catalog query.");return}
   }
  }catch{if(token===selection)detach("Playback changed. Reconnect before fetching.");return}
 }
 if(!manual&&!$("query").value.trim()){say("log","Movie metadata is missing or ambiguous. No title was shared.");return}
 if(token===selection&&(manual||$("auto").checked))await lookup(null,manual?$("source").value:"free",true)
}
async function lookup(id,source=$("source").value,auto=false){
 if(!($("rights").checked||(linked||tabSelection)&&$("auto").checked&&(publicSources.includes(source)||auto&&source==="free"))||!$("query").value.trim()){
  say("log","Enter a title and confirm sharing first.");return
 }
 if(auto&&source!=="free"&&!publicSources.includes(source)){say("log","Use Search to confirm a keyed lookup.");return}
 const token=invalidate();
 const msg={operation:id?"read":"search",id,language:$("language").value,title:$("query").value.trim(),source,rights:true};
 $("search").disabled=true;$("results").replaceChildren();say("log",id?"Checking track…":"Searching…");
 try{
  let data,failed=[];
  if(source==="free"){
   const checks=await Promise.allSettled(publicSources.map(source=>request({...msg,source},token)));
   data={choices:checks.flatMap((r,i)=>{
    if(r.status==="rejected"){failed.push(publicSources[i]);return []}
    return r.value.choices.map(x=>({...x,source:publicSources[i]}))
   })};
  }else data=await request(msg,token,auto);
  if(token!==selection)return;
  if(id){
   await loadText(data.track,token,false,$("fallback").value);if(token!==selection)return;
   say("log",raw?"Loaded for review."+(Number.isInteger(data.remaining)?" Downloads remaining · "+data.remaining:""):"Track unavailable.");
   return
  }
  say("log",data.choices.length?"Verify the source and edition. Loading may use a download credit.":"No match. Try a shorter title or another source.");
  const options=data.choices.map(x=>({...x,source:x.source||source,rank:candidateScore(x,msg.title)})).sort((a,b)=>b.rank-a.rank);
  if(auto&&options.length){
   const exact=options.filter(x=>x.rank>=0);
   if(new Set(exact.map(x=>x.year).filter(Boolean).map(String)).size>1)say("log","Multiple years match. Select the correct edition.");
   else if(new Set(exact.map(x=>x.imdb).filter(Boolean)).size>1)say("log","Multiple titles match. Select the correct edition.");
   else{
    let attempts=0;
    for(const item of exact){
     if(attempts>=3||selection!==token)break;
     try{
      if(fileGrants[item.source]&&canGrant){
       const origins=[item.source==="blender"?new URL(item.id).origin+"/*":fileGrants[item.source][0]];
       if(!await chrome.permissions.contains({origins}))continue
      }
      if(selection!==token)return;
      attempts++;say("log","Checking "+item.source+"…");
      const got=await request({...msg,id:item.id,operation:"read",source:item.source},token,true);
      if(selection!==token)return;
      await loadText(got.track,token,true);
      if(selection!==token)return;
      if(raw){say("log","Automatically loaded · "+item.source+" · "+item.label+". Check the edition before showing.");break}
     }catch{if(selection!==token)return}
    }
    if(!attempts||!raw)say("log","No verified automatic match. Check editions, try Load or choose another source.")
   }
  }
  if(token!==selection)return;
  if(failed.length)$("log").textContent+=" Unavailable · "+failed.join(", ");
  for(const item of options){
   const row=document.createElement("div"),button=document.createElement("button"),link=document.createElement("a");
   link.textContent=item.source+" · "+item.label;link.target="_blank";link.rel="noopener noreferrer";
   if(new URL(item.page).protocol==="https:")link.href=item.page;
   button.textContent="Load";button.onclick=()=>{if(token===selection)lookup(item.id,item.source)};
   row.className="row";row.append(link,button);$("results").append(row)
  }
 }catch(e){if(token===selection)say("log",e instanceof TypeError?"Source unavailable. Try another source or local file.":e.message.slice(0,150))}
 finally{if(token===selection)$("search").disabled=false}
}
$("search").onclick=()=>lookup(null);

let floating=null,tabSelection=null,serviceLabel="",floatEpoch=0;
function syncManual(value){
 const parts=value.trim().split(":");
 if(!parts.length||parts.length>3||!parts.every((n,i)=>/^\d{1,6}$/.test(n)&&(i===0||Number(n)<60)))return false;
 const t=parts.reduce((acc,n)=>acc*60+Number(n),0);
 if(linked||remote||t>864000)return false;
 if(base!=null)base={...base,at:t,since:performance.now()};
 clock=t;$("start").value=String(t);paint();return true
}
// Treat the remembered fragment as sensitive. Never persist it, search online,
// or display a completion. Reject repeated fragments, including shorter cues
// that are also a prefix of a later sentence.
function rememberedLine(value,track){
 if(!value||value.length>160||!track.length)return null;
 const tokens=s=>s.normalize("NFKC").toLowerCase().replace(/[\u200c\u200d\u200e\u200f]/gu,"")
   .replace(/['’]/gu,"").match(/[\p{L}\p{M}\p{N}]+/gu)||[];
 const words=tokens(value),needle=words.join(" ");
 if(!/\p{L}/u.test(needle)||Array.from(needle).length<4)return null;
 const joined=/^[\p{Script=Han}\p{Script=Katakana}\p{Script=Hiragana}ー]+$/u.test(needle);
 if(!joined&&words.length<2)return null;
 let found=null;
 for(const c of track){
  const line=tokens(c.text).join(" ");
  if(!(joined?line.includes(needle):(" "+line+" ").includes(" "+needle+" ")))continue;
  if(found||(!joined&&words.length<3&&line!==needle))return null;
  found=c
 }
 return found&&found.start>=0&&found.start<=864000e6?found:null
}
function syncPanel(){
 if(!floating||floating.closed)return;
 const doc=floating.document;
 for(const id of ["time","caption","state","play","show"]){
  const el=doc.getElementById(id);
  const label=id==="show"?(visible?"Hide CC":"Show CC"):id==="play"?(base?"Pause":"Start") : $(id).textContent;
  if(el.textContent!==label)el.textContent=label
 }
 doc.getElementById("show").setAttribute("aria-pressed",String(visible));
 doc.getElementById("sync").hidden=linked||!!remote||!doc.getElementById("fragment").hidden;
 doc.getElementById("byLine").disabled=!raw;
 if((linked||remote)&&!doc.getElementById("fragment").hidden)doc.getElementById("backTime").click();
 doc.getElementById("speed").value=$("manualRate").value;
 for(const id of ["play","show"])doc.getElementById(id).disabled=$(id).disabled;
 doc.getElementById("shift").textContent=(Number($("offset").value)/1000).toFixed(1)+" s"
}
function shift(by){
 $("offset").value=Math.min(60000,Math.max(-60000,Number($("offset").value)+by));paint()
}
$("float").onclick=async()=>{
 if(floating&&!floating.closed){floating.focus();return}
 try{
  const request=++floatEpoch;
  const child=await documentPictureInPicture.requestWindow({width:468,height:linked?205:264});
  if(request!==floatEpoch){child.close();return}
  const doc=child.document;
  doc.title="NoSpoil";
  const link=doc.createElement("link");link.rel="stylesheet";link.href=chrome.runtime.getURL("companion.css");doc.head.append(link);
  doc.body.className="floating";
  const line=doc.createElement("p");line.id="caption";line.dir="auto";
  const row=doc.createElement("div");row.className="row";
  const top=row.cloneNode();
  for(const id of ["state","time","shift"]){
   const label=doc.createElement("output");label.id=id;top.append(label)
  }
  const brand=doc.createElement("strong");brand.textContent=serviceLabel?"NoSpoil · "+serviceLabel:"NoSpoil";top.prepend(brand);
  for(const [id,label,run] of [["play","Start",()=>$("play").click()],["show","CC",()=>$("show").click()],["minus","−0.5 s",()=>shift(-500)],["plus","+0.5 s",()=>shift(500)]]){
   const b=doc.createElement("button");b.id=id;b.textContent=label;b.onclick=run;row.append(b)
  }
  const sync=doc.createElement("form");sync.id="sync";sync.className="row";
  const input=doc.createElement("input");input.placeholder="0:00:00";input.id="position";
  input.setAttribute("aria-label","Player time in seconds, minutes and seconds, or hours, minutes and seconds");
  input.autocomplete="off";input.maxLength=12;
  const submit=doc.createElement("button");submit.textContent="Set time";
  const speed=$("manualRate").cloneNode(true);speed.id="speed";speed.setAttribute("aria-label","Clock speed");
  speed.onchange=()=>{if(!linked){$("manualRate").value=speed.value;$("manualRate").onchange()}};
  sync.onsubmit=e=>{
   e.preventDefault();
   if(syncManual(input.value)){input.value="";input.setCustomValidity("")}
   else{input.setCustomValidity("Use seconds, m:ss or h:mm:ss.");input.reportValidity()}
  };
  input.oninput=()=>input.setCustomValidity("");
  const command=(id,label)=>{
   const button=doc.createElement("button");button.id=id;button.textContent=label;button.type="button";return button
  };
  const byLine=command("byLine","By line"),back=command("backTime","By time");
  byLine.title="Set the independent clock using words you just heard";
  const fragment=doc.createElement("form");fragment.id="fragment";fragment.className="row";fragment.hidden=true;
  const heard=doc.createElement("input");heard.id="heard";heard.dir="auto";
  heard.placeholder="Words you just heard";heard.maxLength=160;
  heard.setAttribute("aria-label","Words you just heard. Match a line locally.");
  heard.autocomplete="off";heard.spellcheck=false;heard.setAttribute("autocorrect","off");
  const match=command("matchLine","Set by line");match.type="submit";
  const note=doc.createElement("div");note.setAttribute("role","status");note.id="syncNote";
  function changeMode(byWords){
   heard.value="";note.textContent="";fragment.hidden=!byWords;sync.hidden=linked||!!remote||byWords;
   if(byWords)heard.focus()
  }
  byLine.onclick=()=>{if(!linked&&!remote&&raw)changeMode(true)};
  back.onclick=()=>{const focus=!fragment.hidden&&!linked;changeMode(false);if(focus)byLine.focus()};
  fragment.onsubmit=e=>{
   e.preventDefault();
   const cue=!linked&&!remote&&raw&&rememberedLine(heard.value,cues);
   heard.value="";
   if(!cue){note.textContent="No unique match. Try three or more words.";heard.focus();return}
   base=null;clock=correction.movie(cue.start/1e6);$("start").value=String(clock);$("offset").value=0;
   say("play","Start manual clock");say("state","Manual · paused");
   hide();changeMode(false);doc.getElementById("play").focus();
   note.textContent="At line start. Press Start and Show CC."
  };
  heard.oninput=()=>{note.textContent=""};
  doc.addEventListener("click",()=>{note.textContent=""},true);
  sync.append(input,submit,speed,byLine);
  fragment.append(heard,match,back);
  doc.body.append(top,line,row,sync,fragment,note);
  child.onkeydown=e=>{if(e.altKey&&e.key.toLowerCase()==="o"){hide();$("offset").value=0;paint()}};
  child.addEventListener("pagehide",()=>{if(floating===child)floating=null});
  floating=child;syncPanel();
  // A minimized controller can lose animation frames while its floating view stays visible.
  const tick=()=>{
   if(floating!==child||child.closed)return;
   if(document.hidden&&remote)tickClock();
   if(document.hidden&&base!=null){clock=manualNow();paint()}
   child.requestAnimationFrame(tick)
  };
  child.requestAnimationFrame(tick)
 }catch{say("notice","Floating view is unavailable in this browser. Keep Companion beside the video.")}
};
// A title-only action uses the Chrome-provided label after a click. Never
// inject, query the provider, or follow another tab in this mode.
async function useTabLabel(expectedTab=null){
 if(linked){say("notice","Stop following the player before using the browser title.");return}
 const id=++generation;
 resetResults();
 const token=selection;
 try{
  const tab=await chrome.tabs.get(tabId);
  if(id!==generation||token!==selection)return;
  if(expectedTab&&(tab.url!==expectedTab.url||tab.title!==expectedTab.title))throw Error();
  if(!/^https?:\/\//i.test(tab.url||""))throw Error();
  const label=platforms.label(tab);
  const query=movieTitle(label);
  if(!query)throw Error();
  tabSelection={title:tab.title,url:tab.url};
  useDetectedTitle(label);
  $("source").value="free";$("rights").checked=false;
  clearTrack();base=null;if(!remote)clock=0;$("start").value="0";say("play","Start manual clock");
  if(!remote){say("state","Manual clock");say("notice",$("autoClock").checked?"Waiting for subtitles to start sync.":"Start the independent clock with playback. Check the detected title first.")}
  say("log","Detected “"+query+"”. Check the edition before showing captions.");
  if($("auto").checked)await lookup(null,"free",true);
 }catch{
  if(id===generation&&token===selection)detach("No clear movie or episode in this browser title. Start a named title or open a local track.")
 }
}
$("tabTitle").onclick=()=>useTabLabel();
const lostAccess="Tab access unavailable. After the video page loads, activate NoSpoil again on that tab.";
async function prepareQuick(){
 if(!Number.isInteger(tabId)||tabId<=0)return;
 let tab;
 try{tab=await chrome.tabs.get(tabId)}catch{say("notice","Video tab unavailable. Use a local file or activate NoSpoil from an open tab.");return}
 if(!$("quickPanel").hidden||linked||tabSelection)return;
 if(!/^https?:\/\//i.test(tab.url||"")){say("notice",lostAccess);return}
 if($("notice").textContent===lostAccess)say("notice","Tab access restored. Choose a search action when ready.");
 const {name,independent:onlyTitle}=platforms.route(new URL(tab.url));
 serviceLabel=name;
 const videoId=youtubeId(tab.url);
 if(videoId&&new URL(tab.url).pathname.startsWith("/shorts/"))
  say("ytTranscriptLabel","Open this Short in standard watch view in the same tab to import its transcript. Playback may restart.");
 $("ytTools").hidden=!videoId;$("ytTools").dataset.video=videoId;
 document.body.classList.toggle("box",onlyTitle);
 $("boxTools").hidden=$("ccTip").hidden=!onlyTitle;
 $("clockTools").hidden=!onlyTitle||!name;
 if(onlyTitle&&name){
  const bundled=chrome.runtime.id==="llbdogkbjcpimbcifdcbbbfdcfhgmcdl";
  try{
   const pref=localStorage.getItem(rememberClock);
   $("autoClock").checked=pref==="yes"||(pref===null&&bundled)
  }catch{}
  if(bundled)say("clockInstall","Windows Sync is loaded. If the helper cannot connect, reopen NoSpoilSetup.exe and choose Install.");
  autoFollow();
 }
 $("quickRow").prepend($("language").closest("label"));
 $("quickPanel").hidden=false;
 say("quick",onlyTitle?"Search by tab title":"Follow & find");
 $("mini").hidden=!onlyTitle||!window.documentPictureInPicture;
 $("mini").onclick=()=>{
  if($("quick").disabled||linked)return;
  $("float").click();
  if(!(tabSelection&&raw))$("quick").click()
 };
 say("quickPolicy",onlyTitle?
  "Search shares the title and language with five public subtitle catalogs. A public JioHotstar link may supply the title. No page access. Reset time after ads or seeking.":
  "On a trusted page, allow NoSpoil to read movie details, time and subtitles and show controls on the player. If needed, share the title and language with five public catalogs.");
 const update=()=>{
  const text=linked||tabSelection?[$("query").value,$("info").textContent!=="No track loaded."?$("info").textContent:$("log").textContent].filter(Boolean).join(" · "):
   remote?.youtube?"Authorized playback":onlyTitle?[serviceLabel,"Title only · independent clock"].filter(Boolean).join(" · "):"";
  if($("quickStatus").textContent!==text)say("quickStatus",text)
 };
 const watch=new MutationObserver(update);
 for(const id of ["log","info","notice"])watch.observe($(id),{childList:true});
 update();
 $("quick").onclick=async()=>{
  if(linked||$("connect").disabled&&!remote)return;
  if(remote?.youtube){say("notice","Disconnect the player before an external title search.");return}
  const start=generation;
  $("quick").disabled=true;
  try{
   const current=await chrome.tabs.get(tabId);
   if(start!==generation)return;
   if(!/^https?:\/\//i.test(current.url||"")||platforms.route(new URL(current.url)).independent!==onlyTitle||platforms.route(new URL(current.url)).name!==serviceLabel){
    detach("Tab changed. Open NoSpoil again to verify the title.");
    location.reload();return
   }
   $("auto").checked=true;
   if(onlyTitle)await useTabLabel(current);
   else{
    $("authorized").checked=true;$("inlineBar").checked=true;
    await connectPlayer(current)
   }
  }catch{if(start===generation)detach("Activate NoSpoil again from the video tab.")}
  finally{$("quick").disabled=linked}
 }
}
if(!finder&&globalThis.chrome?.tabs){
 chrome.runtime.onMessage.addListener((message,sender)=>{
  if(sender.id===chrome.runtime.id&&!sender.tab&&message?.kind==="grantRetry"&&message.tabId===tabId&&$("quickPanel").hidden)
   prepareQuick()
 });
 prepareQuick();
 chrome.tabs.onUpdated.addListener((id,change,tab)=>{
  if(id===tabId&&remote?.youtube){
   if(remote.switching&&youtubeId(tab.url)===remote.videoId)return;
   if(remote.videoId&&(change.status==="loading"||youtubeId(tab.url)!==remote.videoId)){
    detach("Video changed. Activate again on the new video.");location.reload()
   }
   return
  }
  if(id===tabId&&remote?.url&&(change.status==="loading"||tab.url!==remote.url||tab.title!==remote.title)){detach("Tab changed. Reconnect on the new title.");return}
  if(id===tabId&&tabSelection&&(change.status==="loading"||tab.title!==tabSelection.title||tab.url!==tabSelection.url))detach("Tab changed. Select the new title before searching.")
 });
 chrome.tabs.onRemoved.addListener(id=>{if(id===tabId&&(linked||tabSelection||remote))detach("Tab closed.")})
}
