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
 const data=JSON.stringify({version:1,engine:"0.8.0",cues:track?.cues.length||0,approved:project?.marks.length||0,local:true,automatic:false},null,2);
 $("report").textContent=data;
 $("reportSave").hidden=false;$("reportSave").onclick=()=>download("nospoil-report.json",data)
};

// Corrections are a separate draft branch. No transcript becomes a timing approval.
let corrections={}, pastCorrections=[], futureCorrections=[], draftSerial=0;
function hideDraft(){
 draftSerial++;
 for(const id of ["draftText","draftStart","draftEnd"])$(id).value="";
 $("draftStatus").textContent="";$("corrections").hidden=true
}
function resetCorrections(){
 corrections={};pastCorrections=[];futureCorrections=[];hideDraft()
}
function eligibleDraft(){
 return editing&&track&&!track.vtt&&/\.draft$/i.test(name)&&!$("forced").checked&&
 track.cues.every(c=>c.identifier===String(c.id)&&(!c.protected||c.protected==="script_review")&&c.end<=180000000)
}
function showDraft(c){
 hideDraft();
 if(!eligibleDraft())return;
 const row=corrections[c.id]||c;
 $("corrections").hidden=false;
 $("draftText").value=row.text;$("draftStart").value=seconds(row.start);$("draftEnd").value=seconds(row.end);
 $("revise").disabled=project.locks.includes(c.id);
 $("reverseEdit").disabled=!pastCorrections.length;
 $("repeatEdit").disabled=!futureCorrections.length;
 const count=Object.keys(corrections).length;
 $("draftStatus").textContent=count+" cues revised · draft only";
 $("draftCopy").disabled=$("draftPlan").disabled=!count;
}
function draftStamp(us){
 const ms=us/1000,pad=n=>String(n).padStart(2,"0");
 return pad(Math.floor(ms/3600000))+":"+pad(Math.floor(ms/60000)%60)+":"+pad(Math.floor(ms/1000)%60)+","+String(ms%1000).padStart(3,"0")
}
function revisedText(changes){
 return track.cues.map(c=>{
   const row=changes[c.id]||c;
   return c.id+"\n"+draftStamp(row.start)+" --> "+draftStamp(row.end)+"\n"+row.text+"\n\n"
 }).join("")
}
$("revise").onclick=async()=>{
 if(!eligibleDraft())return;
 const c=cue(),id=++draftSerial;
 if(!c||project.locks.includes(c.id))return;
 const text=$("draftText").value,start=Math.round($("draftStart").valueAsNumber*1e6),end=Math.round($("draftEnd").valueAsNumber*1e6);
 const prior=corrections[c.id-1]||track.cues[c.id-2],next=corrections[c.id+1]||track.cues[c.id];
 if(!text.trim()||/[<>\u0000-\u001f\u2028\u2029]/.test(text)||!Number.isSafeInteger(start)||!Number.isSafeInteger(end)||start%1000||end%1000||start<(prior?.end??0)||end<=start||end>(next?.start??180000000)){
  $("draftStatus").textContent="Check text, millisecond precision and neighbouring cue times.";return
 }
 const changes={...corrections,[c.id]:{text,start,end}};
 if(start===c.start&&end===c.end&&text===c.text)delete changes[c.id];
 const check=await engine({source:revisedText(changes),export:false});
 if(id!==draftSerial||!eligibleDraft()||project.locks.includes(c.id))return;
 if(check.error||check.track.cues.length!==track.cues.length||check.track.cues.some(x=>x.protected&&x.protected!=="script_review")){
  $("draftStatus").textContent="Unsupported draft cue · preserve the source";return
 }
 pastCorrections.push(corrections);pastCorrections=pastCorrections.slice(-100);futureCorrections=[];
 corrections=changes;showDraft(c)
};
$("reverseEdit").onclick=()=>{
 if(!pastCorrections.length)return;
 futureCorrections.push(corrections);corrections=pastCorrections.pop();showDraft(cue())
};
$("repeatEdit").onclick=()=>{
 if(!futureCorrections.length)return;
 pastCorrections.push(corrections);corrections=futureCorrections.pop();showDraft(cue())
};
function saveDraft(plan){
 if(!eligibleDraft()||!Object.keys(corrections).length)return;
 if(project.locks.some(id=>corrections[id])){$("draftStatus").textContent="Unlock the revised cues before saving.";return}
 const stem=name.replace(/\.draft$/i,"");
 download(stem+(plan?".corrections.json":".revised.draft.srt"),plan?JSON.stringify({version:1,digest:track.digest,changes:corrections},null,2):revisedText(corrections))
}
$("draftPlan").onclick=()=>saveDraft(true);
$("draftCopy").onclick=()=>saveDraft(false);
$("forced").addEventListener("change",()=>{if(editing&&cue())showDraft(cue())});

// Offline file review is independent of live playhead history. Keep proposals
// separate from projects until the editor uses the normal approval control.
let scanSerial=0,findings=null,stagedCue=null;
const dismissed=new Set();
function resetDetection(){
 scanSerial++;findings=null;dismissed.clear();
 $("suggestions").hidden=true;$("whyHint").replaceChildren();$("detect").disabled=false;
 $("scanNote").textContent="English dialogue · Suggestions require approval. Audio checks use clips up to 3 minutes and 32 MiB.";
 if(stagedCue!==null){
  if(cue()?.id===stagedCue&&!project?.marks.some(m=>m.id===stagedCue)){
   $("mark").value="";$("approve").disabled=$("compare").disabled=true;reviewId++
  }
  stagedCue=null
 }
}
function eligibleRows(){
 const done=new Set([...project.locks,...project.marks.map(m=>m.id),...dismissed]);
 return findings.filter(row=>row.review.word!=null&&!done.has(row.cue))
}
function showSuggestion(){
 stagedCue=null;
 if(!findings||!editing||!cue())return;
 const rows=eligibleRows(),r=rows.find(row=>row.cue===cue().id);
 $("scanNote").textContent=rows.length+" suggestions left · "+rows.filter(row=>row.estimated_us!=null).length+" with a pause estimate · No automatic edits";
 $("nextHint").disabled=!rows.length;
 $("tryHint").disabled=$("skipHint").disabled=!r;
 const selected=findings[cue().id-1];
 const why=r?r.review.reason.replaceAll("_"," ")+" · start at word "+(r.review.word+1)+" · "+
 (r.estimated_us!=null?"pause near "+seconds(r.estimated_us)+" s · listen before approving":r.timing.replaceAll("_"," ")+" · set time manually"):
 selected.review.word?"Already reviewed or locked":selected.review.reason.replaceAll("_"," ");
 $("whyHint").textContent="Cue "+cue().id+" · "+why
}
function nextSuggestion(){
 if(!findings)return;
 const rows=eligibleRows(),row=rows.find(x=>x.cue>Number(list.value))||rows[0];
 if(row){list.value=String(row.cue);selectCue()}else showSuggestion()
}
function energyFrames(decoded){
 const n=decoded.sampleRate/50,samples=decoded.getChannelData(0),rms=[];
 for(let i=0;i+n<=samples.length;i+=n){
  let sum=0,squares=0;
  for(let j=i;j<i+n;j++){const x=samples[j];sum+=x;squares+=x*x}
  rms.push(Math.min(65535,Math.round(32768*Math.sqrt(Math.max(0,squares/n-(sum/n)**2)))))
 }
 return rms
}
$("listen").onchange=$("contextDepth").onchange=()=>{resetDetection();review()};
$("detect").onclick=async()=>{
 resetDetection();
 const note=$("scanNote");
 if(!track||!editing){note.textContent="Open a track first.";return}
 if(protectedTrack()&&!$("forced").checked&&!editionMismatch()){
  scanDialogue(true);note.textContent="Protected timing · Dialogue flags are available for review only.";return
 }
 if(protectedTrack()||editionMismatch()||!$("edition").value.trim()){
  note.textContent="Check the edition and language. Protected tracks stay unchanged.";return
 }
 const id=scanSerial;
 $("detect").disabled=true;note.textContent="Checking earlier dialogue…";
 try{
  let audio;
  if($("listen").checked){
   if(!mediaFile||mediaFile.size>33554432||!Number.isFinite(video.duration)||video.duration>180){
    note.textContent="Use a local clip up to 3 minutes and 32 MiB, or switch off pause checks.";return
   }
   const decoded=peaks||await new OfflineAudioContext(1,1,8000).decodeAudioData(await mediaFile.arrayBuffer());
   if(id!==scanSerial)return;
   if(Math.abs(video.duration-decoded.duration)>.25){note.textContent="Audio length differs from the video. Use manual timing.";return}
   peaks=decoded;showWave();audio={version:1,digest:track.digest,rms:energyFrames(peaks)}
  }
  const result=await engine({source,export:false,context:Number($("contextDepth").value),limits:profile(),audio});
  if(id!==scanSerial)return;
  if(!result.review_only||result.findings?.length!==track.cues.length){note.textContent="Scan unavailable · keep source";return}
  // Two-cue mode narrows eligibility. A longer history can veto a stale reveal.
  if($("contextDepth").value==="2"){
   const check=await engine({source,export:false,context:8,limits:profile()});
   if(id!==scanSerial)return;
   if(!check.review_only||check.findings?.length!==track.cues.length){note.textContent="History check failed · keep source";return}
   for(const [i,row] of result.findings.entries()){
    if(row.review.word!=null&&row.review.word!==check.findings[i].review.word){
     row.review={...check.findings[i].review,word:null,reason:"longer_context_conflict",uncertain:true};
     row.estimated_us=null;row.timing="keep_source"
    }
   }
  }
  findings=result.findings;$("suggestions").hidden=false;
  const first=eligibleRows()[0];
  if(first){list.value=String(first.cue);selectCue()}else showSuggestion()
 }catch{if(id===scanSerial)note.textContent="Audio unavailable · try text alone or use manual timing."}
 finally{if(id===scanSerial)$("detect").disabled=false}
};
$("nextHint").onclick=nextSuggestion;
$("tryHint").onclick=()=>{
 if(!editing||!findings||protectedTrack()||editionMismatch())return;
 const row=eligibleRows().find(r=>r.cue===cue().id);
 if(!row)return;
 $("word").value=String(row.review.word);
 $("mark").value=row.estimated_us==null?"":seconds(row.estimated_us);
 stagedCue=row.cue;review()
};
$("skipHint").onclick=()=>{
 if(!findings)return;
 dismissed.add(cue().id);selectCue();nextSuggestion()
};
$("saveScan").onclick=()=>{
 if(findings&&editing)download("nospoil-detection.json",JSON.stringify({version:2,review_only:true,prior_cues:Number($("contextDepth").value),veto_depth:8,audio:$("listen").checked,findings}))
};

let dialogueFlags=[], activeScan=null, incomingReview=null;
const ruleInputs=["ruleQuestion","ruleAnswer","ruleExclude"];
function stopDialogueScan(){
 if(!activeScan)return;
 activeScan.cancel();
 activeScan=null
}
function clearDialogue(discard=false){
 stopDialogueScan();
 if(discard)incomingReview=null;
 dialogueFlags=[];
 const mark=$("dialogue").querySelector("mark");
 if(mark)mark.replaceWith(mark.textContent);
 if(discard)for(const id of ["watchTerms",...ruleInputs])$(id).value="";
 $("nextDialogue").disabled=$("ignoreDialogue").disabled=true;
 $("dialogueStatus").textContent="";
}
function showDialogue(){
 if(!editing||!track||activeScan)return;
 const current=cue(),box=$("dialogue");
 const flag=dialogueFlags.find(x=>x.cue===current?.id);
 if(current){
  const parts=dialogueReview.excerpt(current.text,flag,$("watchTerms").value);
  if(parts){
   const mark=document.createElement("mark");
   mark.textContent=parts[1];
   box.replaceChildren(parts[0],mark,parts[2])
  }else box.textContent=current.text
 }
 $("nextDialogue").disabled=!dialogueFlags.length;
 $("ignoreDialogue").disabled=!flag;
 const route=flag?.answer?" · "+(flag.question===flag.answer?flag.answer:flag.question+" → "+flag.answer):"";
 const extra=flag?" · Cue "+flag.cue+" · "+flag.reason.replaceAll("_"," ")+route:"";
 $("dialogueStatus").textContent=$("forced").checked?"Protected track · Dialogue scan off":
   dialogueFlags.length+" review flag"+(dialogueFlags.length===1?"":"s")+extra+" · Timing unchanged";
}
function scanDialogue(jump){
 clearDialogue();
 if(!editing||!track)return;
 if($("forced").checked){showDialogue();return}
 const [question,answer,exclude]=ruleInputs.map(id=>$(id).value.trim());
 if((question||answer||exclude)&&(!question||!answer)){
  $("dialogueStatus").textContent="Enter both question and answer phrases or clear the custom rule.";return
 }
 const args=[track.cues,$("watchTerms").value,$("written").value,{question,answer,exclude}];
 const complete=flags=>{
  dialogueFlags=flags;
  if(jump&&flags.length){list.value=String(flags[0].cue);selectCue()}
  else showDialogue()
 };
 if(incomingReview){
  const entry=incomingReview;incomingReview=null;
  if(entry.track===track&&entry.language===$("written").value&&!args[1]&&!question&&!answer&&!exclude){
   complete(entry.flags);return
  }
 }
 if(track.cues.length<=128&&!dialogueReview.needsContext(args)){complete(dialogueReview.detect(...args));return}
 // Isolate long jobs. Terminate on editor exit or track change to discard private text.
 const fail=()=>{
  stopDialogueScan();
  $("dialogueStatus").textContent="Dialogue scan interrupted. Timing unchanged. Select Scan dialogue to retry."
 };
 $("dialogueStatus").textContent="Scanning dialogue…";
 const job=activeScan=dialogueReview.scan(args,source,flags=>{
  if(activeScan!==job)return;
  stopDialogueScan();complete(flags)
 },()=>{if(activeScan===job)fail()});
}
$("reviewLanguages").onclick=()=>scanDialogue(true);
// Receive one explicit Companion handoff in a fresh extension tab only.
if(location.protocol==="chrome-extension:"&&/^#review-[0-9a-f-]{36}$/u.test(location.hash)){
 const channel=new BroadcastChannel(location.hash.slice(1));
 window.history.replaceState(null,"",location.pathname);
 const end=()=>{channel.close();clearTimeout(timeout)};
 const timeout=setTimeout(()=>{end();status("Review expired. Open it again from Companion.")},15000);
 addEventListener("pagehide",end,{once:true});
 channel.onmessage=async({data})=>{
  end();
  if(generation||track||editing||typeof data?.text!=="string"||!data.text||data.text.length>8388608)return;
  try{
   if([...$("written").options].some(o=>o.value===data.language))$("written").value=data.language;
   const pendingImport=openTrack(new File([data.text],data.vtt?"review.vtt":"review.srt"));
   const id=generation+1; // A successful import clears the old project via blank().
   await pendingImport;
   if(id!==generation||!track||source!==data.text||editing)return;
   if(Array.isArray(data.flags)&&data.flags.every(f=>f?.review_only===true&&track.cues[f.cue-1]?.id===f.cue))
    incomingReview={track,language:data.language,flags:data.flags};
   $("edit").click()
  }catch{status("Review unavailable. Import a saved copy.")}
 };
 channel.postMessage("ready")
}
for(const id of ["watchTerms",...ruleInputs])$(id).oninput=()=>{
 clearDialogue();$("dialogueStatus").textContent="Select Scan dialogue to check the updated phrases."
};
$("nextDialogue").onclick=()=>{
 if(!editing||!dialogueFlags.length)return;
 list.value=String((dialogueFlags.find(x=>x.cue>Number(list.value))||dialogueFlags[0]).cue);
 selectCue()
};
$("ignoreDialogue").onclick=()=>{
 if(!editing||!cue())return;
 dialogueFlags=dialogueFlags.filter(x=>x.cue!==cue().id);
 showDialogue()
};
