"use strict";
const $=id=>document.getElementById(id), say=(id,text)=>$(id).textContent=text;
const fileGrants={archive:['https://*.archive.org/*'],nasa:['https://images-assets.nasa.gov/*'],blender:['https://durian.blender.org/*','https://download.blender.org/*']};
const tabId=Number(new URLSearchParams(location.search).get("tab"));
let network=new AbortController(),probeTime=0;
let generation=0,selection=0,loadId=0,clock=0,base=null,linked=false,visible=false,native=false,raw="",adjusted="",vtt=false,cues=[],prefix=[],duration=0;
const restricted=/(\.|^)(netflix\.com|hotstar\.com|jiohotstar\.com|primevideo\.com|amazon\.[a-z.]+|youtube\.com|youtube-nocookie\.com|youtu\.be|disneyplus\.com|jiocinema\.com)$/i;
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
function paint(){
 const t=Math.round(clock*1e6)-Math.max(-60000,Math.min(60000,Number($("offset").value)||0))*1000;
 say("time",clock.toFixed(3)+" s");
 let a=0,b=prefix.length;
 while(a<b){const k=(a+b)>>1;if(prefix[k]<=t)a=k+1;else b=k}
 const lines=[];
 if(visible&&!native)for(let i=a;i<cues.length&&cues[i].start<=t;i++)if(cues[i].end>t)lines.push(cues[i].text);
 say("caption",lines.join("\n"));
}
function hide(){visible=false;say("show","Show captions");paint()}
function clearTrack(){
 loadId++;hide();raw="";adjusted="";$("saveCopy").hidden=true;cues=[];prefix=[];$("show").disabled=$("sendTrack").disabled=$("save").disabled=true;
 say("info","No track loaded.");$("file").value=""
}
function manualNow(){return base.at+(performance.now()-base.since)*base.rate/1000}
function manualRate(){return Number($("manualRate").value)||1}
$("manualRate").onchange=()=>{
 if(base!=null)base={at:manualNow(),since:performance.now(),rate:manualRate()}
};
function setClock(){
 if(base!=null){clock=manualNow();paint()}
 requestAnimationFrame(setClock)
}
setClock();
function release(){
 if(documentId&&connection)probe("stop").catch(()=>{});
 documentId="";connection=""
}
addEventListener("pagehide",release);
function detach(reason){
 release();
 generation++;$("fallback").value="";linked=false;native=false;base=null;$("manualRate").disabled=false;$("manualRate").value="1";duration=clock=0;
 clearTrack();$("native").disabled=true;
 $("connect").disabled=false;$("play").disabled=false;say("play","Start manual clock");
 say("state","Manual clock");say("notice",reason);$("query").value="";$("rights").checked=false;
 $("auto").checked=false;$("authorized").checked=false;$("offset").value=0;$("start").value=0;resetResults()
}
$("revoke").onclick=async()=>{
 detach("Cleared.");
 const rights=[...Object.values(fileGrants).flat().map(origin=>({origins:[origin]})),{permissions:["nativeMessaging"]}];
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
function sample(op,id,language,origin){
 if(location.origin!==origin)return null;
 if(op==="stop"){if(globalThis.__nosp?.id===id)delete globalThis.__nosp;return null}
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
  globalThis.__nosp={id,video,doc,frame:doc.location.href,frameTitle:doc.title,url:location.href,src:video.currentSrc,title:document.title};
 }
 const s=globalThis.__nosp,v=s?.video;
 if(!v||s.id!==id||!v.isConnected||s.url!==location.href||s.src!==v.currentSrc||s.title!==document.title||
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
 return {time:v.currentTime,duration:v.duration,paused:v.paused,seeking:v.seeking,showing:tracks.some(t=>t.mode==="showing"),title:op==="attach"?document.title.slice(0,140):undefined}
}
let documentId="",connection="",originAtAttach="";
async function probe(op){
 const expected=connection;
 const target=documentId?{tabId,documentIds:[documentId]}:{tabId};
 const [record]=await chrome.scripting.executeScript({target,func:sample,args:[op,connection,$("language").value,originAtAttach]});
 if(op==="stop")return;
 if(expected!==connection||!record?.result||!record.documentId)throw Error("Clock unavailable or episode changed.");
 if(op==="attach")documentId=record.documentId;
 return record.result
}
// Never paint a stale sample if polling is suspended or an old document replies late.
function apply(r){
 probeTime=performance.now();
 if(duration&&Math.abs(duration-r.duration)>1)throw Error("Edition changed.");
 duration=r.duration;clock=r.time;native=r.showing||r.seeking;$("show").disabled=!raw||native;
 say("state",r.seeking?"Seeking":r.paused?"Paused":"Following tab");
 say("notice",r.showing?"Player captions visible. Companion paused.":"Player stays in control. Alt+O hides captions.");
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
  apply(r);setTimeout(()=>poll(id),100)
 }catch{if(generation===id)detach("Connection ended. Check the edition and reconnect.")}
}
$("connect").onclick=async()=>{
 if(!$("authorized").checked){say("notice","Confirm permission first.");return}
 const g=++generation;
 $("connect").disabled=true;
 try{
  const tab=await chrome.tabs.get(tabId);
  const url=new URL(tab.url);
  if(!["http:","https:"].includes(url.protocol)||restricted.test(url.hostname.replace(/\.$/,"")))throw Error();
  if(g!==generation)return;originAtAttach=url.origin;connection=crypto.randomUUID();documentId="";
  const r=await probe("attach");
  if(g!==generation)return;
  base=null;clearTrack();linked=true;$("manualRate").disabled=true;$("native").disabled=false;$("play").disabled=true;
  $("query").value=r.title;$("rights").checked=false;resetResults();apply(r);poll(g);if($("auto").checked)automatic()
 }catch{if(g===generation)detach("No authorized video clock. Use a manual title and start time.")}
};
function stamp(s){
 const n=Math.round(s*1000),pad=n=>String(n).padStart(2,"0");
 return pad(Math.floor(n/3600000))+":"+pad(Math.floor(n/60000)%60)+":"+pad(Math.floor(n/1000)%60)+","+String(n%1000).padStart(3,"0")
}
// Only retry spelling variants of a clock or separator, never infer a time,
// renumber cues, change their order, discard dialogue or repair WebVTT.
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
  let result=await parse(text),retry=null;
  if(stale())return;
  if(!result?.track?.cues?.length){
   retry=compatibleSrt(text);
   if(retry)result=await parse(retry)
  }
  if(stale())return;
  if(!result?.track?.cues?.length)throw Error(result?.error||"invalid");
  cues=result.track.cues;let end=0;
  prefix=cues.map(c=>end=Math.max(c.end,end));
  if(duration&&(end>duration*1e6+2000000||onlineMatch&&end<duration*700000))throw Error();
  raw=data;vtt=result.track.vtt;$("sendTrack").disabled=$("save").disabled=false;$("show").disabled=native;
  adjusted=retry||(converted?text:"");
  $("saveCopy").hidden=!adjusted;
  const method=(converted?" Converted to UTF-8.":"")+(retry?" Standardized SRT separators for display.":"");
  say("info",cues.length+" cues · ends at "+(end/1e6).toFixed(1)+" s."+method+" Confirm edition before showing.")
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
if(finder)for(const field of ["query","source","rights"])$(field).addEventListener("input",clearTrack);
$("language").onchange=()=>{clearTrack();if(linked&&$("auto").checked)automatic()};
$("auto").onchange=()=>{resetResults();if(linked&&$("auto").checked)automatic()};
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
 if(!imdb)args.set("q",query);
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
 if(token===selection&&(manual||$("auto").checked))await lookup(null,manual?$("source").value:"free",true)
}
async function lookup(id,source=$("source").value,auto=false){
 if(!($("rights").checked||linked&&$("auto").checked&&publicSources.includes(source)||auto&&linked&&$("auto").checked&&source==="free")||!$("query").value.trim()){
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
   if(new Set(exact.map(x=>x.year).filter(Boolean)).size>1)say("log","Multiple years match. Select the correct edition.");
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
