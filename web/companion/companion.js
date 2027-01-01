"use strict";
const $=id=>document.getElementById(id), say=(id,text)=>$(id).textContent=text;
const tabId=Number(new URLSearchParams(location.search).get("tab"));
let generation=0,selection=0,loadId=0,clock=0,base=null,linked=false,visible=false,native=false,raw="",vtt=false,cues=[],prefix=[],duration=0;
const restricted=/(\.|^)(netflix\.com|hotstar\.com|jiohotstar\.com|primevideo\.com|amazon\.[a-z.]+|youtube\.com|youtube-nocookie\.com|youtu\.be|disneyplus\.com|jiocinema\.com)$/i;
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
 loadId++;hide();raw="";cues=[];prefix=[];$("show").disabled=$("save").disabled=true;
 say("info","No track loaded.");$("file").value=""
}
function setClock(){
 if(base!=null){clock=base+(performance.now()/1000);paint()}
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
 generation++;linked=false;native=false;base=null;duration=clock=0;
 clearTrack();$("native").disabled=true;
 $("connect").disabled=false;$("play").disabled=false;say("play","Start manual clock");
 say("state","Manual clock");say("notice",reason);$("query").value="";$("rights").checked=false;
 $("authorized").checked=false;$("offset").value=0;$("start").value=0;resetResults()
}
$("revoke").onclick=async()=>{
 detach("Cleared.");
 const rights=[{origins:["https://*.archive.org/*"]},{permissions:["nativeMessaging"]}];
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
  clock=at;base=at-performance.now()/1000;say("play","Pause");say("state","Manual · playing")
 }else{base=null;$("start").value=clock.toFixed(3);say("play","Start manual clock");say("state","Manual · paused")}
 paint()
};
$("start").oninput=()=>{if(base==null&&!linked){clock=Math.max(0,Math.min(864000,Number($("start").value)||0));paint()}};
// Executed in the isolated world on one explicitly authorized top frame.
// No player state changes. The isolated state is dropped when the document changes.
function sample(op,id,language,origin){
 if(location.origin!==origin)return null;
 if(op==="stop"){if(globalThis.__nosp?.id===id)delete globalThis.__nosp;return null}
 const list=document.querySelectorAll("video");
 if(list.length!==1)return null;
 const v=list[0];
 if(v.mediaKeys||!v.currentSrc||!isFinite(v.duration)||v.duration<=0||!isFinite(v.currentTime))return null;
 if(op==="attach")globalThis.__nosp={id,video:v,url:location.href,src:v.currentSrc,title:document.title};
 const s=globalThis.__nosp;
 if(!s||s.id!==id||s.video!==v||s.url!==location.href||s.src!==v.currentSrc||s.title!==document.title)return null;
 const tracks=Array.from(v.textTracks).filter(t=>["captions","subtitles"].includes(t.kind));
 if(op==="track"){
  const eligible=tracks.filter(t=>t.language.split("-")[0]===language&&t.mode!=="disabled"&&t.cues?.length);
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
 const target=documentId?{tabId,documentIds:[documentId]}:{tabId};
 const [record]=await chrome.scripting.executeScript({target,func:sample,args:[op,connection,$("language").value,originAtAttach]});
 if(op==="stop")return;
 if(!record?.result||!record.documentId)throw Error("Clock unavailable or episode changed.");
 if(op==="attach")documentId=record.documentId;
 return record.result
}
function apply(r){
 if(duration&&Math.abs(duration-r.duration)>1)throw Error("Edition changed.");
 duration=r.duration;clock=r.time;native=r.showing||r.seeking;$("show").disabled=!raw||native;
 say("state",r.seeking?"Seeking":r.paused?"Paused":"Following tab");
 say("notice",r.showing?"Player captions visible. Companion paused.":"Player stays in control. Alt+O hides captions.");
 paint()
}
async function poll(id){
 if(generation!==id||!linked)return;
 try{
  const r=await probe("clock");if(generation!==id)return;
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
  base=null;clearTrack();linked=true;$("native").disabled=false;$("play").disabled=true;
  $("query").value=r.title;$("rights").checked=false;resetResults();apply(r);poll(g)
 }catch{if(g===generation)detach("No authorized video clock. Use a manual title and start time.")}
};
function stamp(s){
 const n=Math.round(s*1000),pad=n=>String(n).padStart(2,"0");
 return pad(Math.floor(n/3600000))+":"+pad(Math.floor(n/60000)%60)+":"+pad(Math.floor(n/1000)%60)+","+String(n%1000).padStart(3,"0")
}
async function loadText(promise){
 clearTrack();const seq=loadId;
 let worker,timeout;
 try{
  const text=await promise;
  if(seq!==loadId)return;
  if(!text||new TextEncoder().encode(text).length>8388608)throw Error();
  worker=new Worker("engine.js");
  const result=await new Promise((resolve,reject)=>{
   worker.onmessage=e=>resolve(e.data.result);worker.onerror=reject;
   timeout=setTimeout(reject,12000);worker.postMessage({id:1,request:{source:text,export:false}})
  });
  if(seq!==loadId)return;
  if(!result?.track?.cues?.length)throw Error();
  cues=result.track.cues;let end=0;
  prefix=cues.map(c=>end=Math.max(c.end,end));
  if(duration&&end>duration*1e6+2000000)throw Error();
  raw=text;vtt=result.track.vtt;$("save").disabled=false;$("show").disabled=native;
  say("info",cues.length+" cues · ends at "+(end/1e6).toFixed(1)+" s. Confirm edition before showing.")
 }catch{if(seq===loadId){clearTrack();say("info","No usable track or duration mismatch. Try another edition or a local SRT.")}}
 finally{clearTimeout(timeout);worker?.terminate()}
}
$("native").onclick=async()=>{
 const id=generation;
 try{
  const r=await probe("track");if(id!==generation)return;
  if(!r.entries){say("info","No single readable track in this language. Search below or use a file.");return}
  loadText(r.entries.map(([a,b,t],i)=>(i+1)+"\n"+stamp(a)+" --> "+stamp(b)+"\n"+t+"\n\n").join(""))
 }catch{if(id===generation)detach("Track unavailable. Use the manual clock.")}
};
$("file").onchange=()=>{
 const file=$("file").files[0];if(!file)return;
 if(file.size>8388608){clearTrack();say("info","File exceeds 8 MiB.");return}
 loadText(file.arrayBuffer().then(data=>new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(data)))
};
$("save").onclick=()=>{
 if(!raw)return;
 const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([raw],{type:"text/plain;charset=utf-8"}));
 a.download=vtt?"original.vtt":"original.srt";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000)
};


function resetResults(){
 selection++;$("results").replaceChildren();$("search").disabled=false;
 say("log","Choose a source and confirm the title. Only the selected service gets your query.")
}
for(const name of ["query","language","source","rights"])$(name).oninput=resetResults;
async function publicText(url,archive=false){
 const res=await fetch(url,{credentials:"omit",referrerPolicy:"no-referrer",redirect:archive?"follow":"error",cache:"no-store",
  headers:archive?{}:{"Api-User-Agent":"NoSpoil/0.4.0 (local subtitle companion)"},signal:AbortSignal.timeout(15000)});
 if(!res.ok)throw Error("Source unavailable. Check limits or select a different source.");
 const reader=res.body.getReader(),decoder=new TextDecoder("utf-8",{fatal:true});let size=0,text="";
 while(true){
  const {done,value}=await reader.read();if(done)break;
  if((size+=value.length)>2097152){await reader.cancel();throw Error("Response too large.")}
  text+=decoder.decode(value,{stream:true})
 }
 return text+decoder.decode()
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
    id:d.identifier,label:String(d.title).slice(0,160)+" · check language",page:base+"/details/"+d.identifier}))}
 }
 if(!/^[a-z0-9_][a-z0-9_.-]{0,119}$/i.test(id))throw Error("Check the edition.");
 const item=JSON.parse(await publicText(base+"/metadata/"+id,true));
 if(item.is_dark||item.metadata["access-restricted-item"]||item.metadata.identifier!==id||
    !/^https?:\/\/creativecommons\.org\/(licenses\/by(-sa)?\/|publicdomain\/)/.test(item.metadata.licenseurl))throw Error("Access or license unclear.");
 const files=item.files.filter(f=>!f.private&&Number(f.size)<=800000&&/^[^/\\]{1,220}\.srt$/i.test(f.name));
 let wanted=files.filter(f=>new RegExp("[_.-]"+language+"[.]srt$","i").test(f.name));
 if(!wanted.length&&files.length===1&&(language==="te"?["te","tel","telugu"]:["en","eng","english"]).includes(String(item.metadata.language).toLowerCase()))wanted=files;
 if(wanted.length!==1)throw Error("Language or edition unclear. Select a different item.");
 return {track:await publicText(base+"/download/"+id+"/"+encodeURIComponent(wanted[0].name),true)}
}
async function commons(message){
 const {title,language,id}=message;
 const q=title.replace(/[^\p{L}\p{M}\p{N} '.-]/gu," ").trim();
 if(!q)throw Error("Check the title.");
 const args=id?{pageids:id,prop:"revisions",rvslots:"main",rvprop:"content"}:
  {list:"search",srnamespace:102,srsearch:q+" intitle:"+language+".srt",srprop:"size",srlimit:12};
 const url="https://commons.wikimedia.org/w/api.php?"+new URLSearchParams({...args,origin:"*",action:"query",format:"json",formatversion:2});
 const body=JSON.parse(await publicText(url)).query;
 const matches=p=>p.ns===102&&p.title.toLowerCase().endsWith("."+language+".srt")&&
   p.title.replaceAll("_"," ").toLowerCase().includes(q.toLowerCase());
 if(id){
  const p=body.pages[0];
  if(!matches(p)||String(p.pageid)!==id)throw Error("Selection changed.");
  return {track:p.revisions[0].slots.main.content}
 }
 return {choices:body.search.filter(matches).slice(0,8).map(p=>({id:String(p.pageid),label:p.title.slice(10,190),
   page:"https://commons.wikimedia.org/wiki/"+encodeURIComponent(p.title)}))}
}
async function tsdb({title,language,id}){
 const home="https://api.thesubtitledb.org";
 if(id){
  if(!/^\/get\/[a-zA-Z0-9_-]{4,128}$/.test(id))throw Error("File link unavailable.");
  return {track:await publicText(home+id+"?client=NoSpoil",true)}
 }
 const parts=title.match(/^(.*?)(?:\s+S(\d{1,3})E(\d{1,4}))?$/i);
 const query=parts[1].trim(), imdb=/^tt\d{5,12}$/i.test(query);
 const args=new URLSearchParams({lang:language,format:"srt",limit:40});
 if(!imdb)args.set("q",query);
 const route=(imdb?"by-imdb/"+query.toLowerCase():"by-title")+(parts[2]?"/season/"+Number(parts[2])+"/episode/"+Number(parts[3]):"");
 const result=JSON.parse(await publicText(home+"/v1/"+route+"?"+args,true));
 const name=[result.title?.name,result.title?.year,result.title?.imdb].filter(Boolean).join(" · ");
 return {choices:(result.subtitles?.items||[]).filter(x=>x.language===language&&x.format==="srt"&&x.bytes<=2097152&&/^https:\/\/api\.thesubtitledb\.org\/get\/[a-z0-9_-]{4,128}$/i.test(x.download_url)).map(x=>({
   id:new URL(x.download_url).pathname,label:[name,x.release_name,x.hearing_impaired?"SDH":"",x.ai_transcribed?"AI transcript":"",x.cues+" cues",x.duration_s+" s"].filter(Boolean).join(" · ").slice(0,230),page:"https://thesubtitledb.org/"
 }))}
}
async function request(msg,token){
 if(msg.source==="commons")return commons(msg);
 if(msg.source==="tsdb")return tsdb(msg);
 if(msg.source==="archive"){
  if(msg.id&&!await chrome.permissions.request({origins:["https://*.archive.org/*"]}))throw Error("Archive download access declined. Use the source link or the Python helper.");
  if(token!==selection)throw Error("Selection changed.");
  return archiveLookup(msg)
 }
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
async function lookup(id,source=$("source").value){
 if(!$("rights").checked||!$("query").value.trim()){say("log","Enter a title and confirm sharing first.");return}
 const token=++selection;
 const msg={operation:id?"read":"search",id,language:$("language").value,title:$("query").value.trim(),source,rights:true};
 $("search").disabled=true;$("results").replaceChildren();say("log",id?"Checking track…":"Searching…");
 try{
  let data,failed=[];
  if(source==="free"){
   const providers=["tsdb","commons","archive"];
   const checks=await Promise.allSettled(providers.map(source=>request({...msg,source},token)));
   data={choices:checks.flatMap((r,i)=>{
    if(r.status==="rejected"){failed.push(providers[i]);return []}
    return r.value.choices.map(x=>({...x,source:providers[i]}))
   })};
  }else data=await request(msg,token);
  if(token!==selection)return;
  if(id){
   await loadText(data.track);if(token!==selection)return;
   say("log",raw?"Loaded for review."+(Number.isInteger(data.remaining)?" Downloads remaining · "+data.remaining:""):"Track unavailable.");
   return
  }
  say("log",data.choices.length?"Verify the source and edition. Loading may use a download credit.":"No match. Try a shorter title or another source.");
  if(failed.length)$("log").textContent+=" Unavailable · "+failed.join(", ");
  for(const item of data.choices){
   const row=document.createElement("div"),button=document.createElement("button"),link=document.createElement("a");
   link.textContent=(item.source?item.source+" · ":"")+item.label;link.target="_blank";link.rel="noopener noreferrer";
   if(new URL(item.page).protocol==="https:")link.href=item.page;
   button.textContent="Load";button.onclick=()=>{if(token===selection)lookup(item.id,item.source||source)};
   row.className="row";row.append(link,button);$("results").append(row)
  }
 }catch(e){if(token===selection)say("log",e instanceof TypeError?"Source unavailable. Try another source or local file.":e.message.slice(0,150))}
 finally{if(token===selection)$("search").disabled=false}
}
$("search").onclick=()=>lookup(null);
