// Metadata and explicit local file handling. No URL or filesystem input from a page.
let mediaFile,mediaId=null,mediaSerial=0,peaks=null,editionAtApproval=null;
async function hashBytes(buffer){
 const h=await crypto.subtle.digest("SHA-256",buffer);
 return Array.from(new Uint8Array(h),n=>n.toString(16).padStart(2,"0")).join("")
}
async function identifyMedia(file){
 mediaFile=file;peaks=null;mediaId=null;
 const n=++mediaSerial;
 const positions=[0,Math.floor(file.size/2),Math.max(0,file.size-65536)];
 const data=await new Blob([String(file.size),...positions.map(i=>file.slice(i,i+65536))]).arrayBuffer();
 const id=await hashBytes(data);
 if(n===mediaSerial)mediaId=id
}
function showWave(){
 const canvas=$("wave"),c=cue();
 canvas.hidden=!editing||!peaks||!c;
 const ctx=canvas.getContext("2d");
 ctx.clearRect(0,0,canvas.width,canvas.height);
 if(canvas.hidden)return;
 const a=Math.floor(c.start/1e6*peaks.sampleRate),b=Math.floor(c.end/1e6*peaks.sampleRate);
 const samples=peaks.getChannelData(0);
 const step=(b-a)/canvas.width;
 ctx.fillStyle="#8bc8af";
 for(let i=0;i<canvas.width;i++){
  let peak=0;
  for(let j=Math.floor(a+i*step);j<Math.min(samples.length,a+(i+1)*step);j+=Math.max(1,Math.floor(step/128)))peak=Math.max(peak,Math.abs(samples[j]));
  ctx.fillRect(i,48-46*peak,1,Math.max(1,92*peak))
 }
 const pos=(Number($("mark").value)*1e6-c.start)/(c.end-c.start);
 if(pos>=0&&pos<=1){ctx.fillStyle="#ffbe81";ctx.fillRect(pos*canvas.width,0,3,96)}
}
$("wave").onclick=e=>{
 const c=cue(),rect=e.currentTarget.getBoundingClientRect();
 $("mark").value=seconds(c.start+(c.end-c.start)*(e.clientX-rect.left)/rect.width);review()
};
$("scan").onclick=async()=>{
 if(!mediaFile||mediaFile.size>33554432||!Number.isFinite(video.duration)||video.duration>180){$("reason").textContent="Waveform needs a local clip up to 3 minutes and 32 MiB.";return}
 const n=mediaSerial;
 $("scan").disabled=true;
 try{
  const ctx=new OfflineAudioContext(1,1,8000);
  const decoded=await ctx.decodeAudioData(await mediaFile.arrayBuffer());
  if(n===mediaSerial&&editing){peaks=decoded;showWave()}
 }catch{$("reason").textContent="Waveform unavailable · use the playhead."}
 finally{$("scan").disabled=false}
};
const packs={
 en:{file:"en-ru-uk.tzf.gz",bytes:33400935,hash:"5215d4e6c90b9c119f1267862d83833ba5b6ea9c28c5df4ebefe4265e26f2f53"},
 te:{file:"ta-te-kn-ml.tzf.gz",bytes:38749394,hash:"650a602c38c3472f0edc7aed79419fa059dc1b8887dc2e49e2333503add04853"}
};
const staged=new Map();
function packInfo(){
 const key=$("packLanguage").value,p=packs[key];
 $("packInfo").textContent=p.file+" · "+p.bytes+" bytes · "+(staged.has(key)?"verified in memory":"not loaded");
 $("removePack").disabled=!staged.has(key)
}
$("packLanguage").onchange=packInfo;
$("removePack").onclick=()=>{staged.delete($("packLanguage").value);packInfo()};
picker("verifyPack","packFile",async f=>{
 const key=$("packLanguage").value,p=packs[key];
 if(f.size!==p.bytes){$("packInfo").textContent="Size mismatch · previous pack retained";return}
 const data=await f.arrayBuffer();
 if(await hashBytes(data)!==p.hash){$("packInfo").textContent="Digest mismatch · previous pack retained";return}
 staged.set(key,data);packInfo()
});
packInfo();
let batchToken=0,batch=[];
$("cancelBatch").onclick=()=>{batchToken++;batch=[];$("jobs").replaceChildren();$("batchSummary").textContent="Cancelled · cleared pending items"};
$("chooseBatch").onclick=()=>$("many").click();
$("many").onchange=async e=>{
 const files=Array.from(e.target.files);e.target.value="";
 const job=++batchToken,seen=new Set(),names=new Set();
 batch=[];$("jobs").replaceChildren();
 if(files.length>200){$("batchSummary").textContent="Select at most 200 tracks.";return}
 let errors=0;
 for(const file of files){
   if(job!==batchToken||!editing)return;
   const proposed=file.name.replace(/\.(srt|vtt)$/i,".nospoil.$1");
   const row=document.createElement("li");
   const item=await batchRead(file);
   if(job!==batchToken||!editing)return;
   let result=item.error;
   if(!result&&seen.has(item.track.digest))result="duplicate";
   if(!result&&(proposed===file.name||names.has(proposed.toLowerCase())))result="name conflict";
   if(result){errors++;row.textContent=file.name+" · "+result}
   else{
    seen.add(item.track.digest);names.add(proposed.toLowerCase());
    row.textContent=proposed+" ";
    const button=document.createElement("button");button.textContent="Review";
    button.onclick=()=>openTrack(file).catch(()=>status("Check encoding"));
    row.append(button);batch.push({file,proposed})
   }
   $("jobs").append(row);
   $("batchSummary").textContent=(batch.length+errors)+" / "+files.length+" checked · "+errors+" skipped"
 }
};
async function batchRead(file){
 try{
  if(file.size>8388608)return {error:"input limit"};
  const source=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true}).decode(await file.arrayBuffer());
  return await engine({source,export:false})
 }catch{return {error:"encoding review"}}
}
$("diagnostics").onclick=()=>{
 const data=JSON.stringify({version:1,engine:"0.1.0-alpha.1",cues:track?.cues.length||0,approved:project?.marks.length||0,local:true,automatic:false},null,2);
 $("report").textContent=data;
 $("reportSave").hidden=false;$("reportSave").onclick=()=>download("nospoil-report.json",data)
};
