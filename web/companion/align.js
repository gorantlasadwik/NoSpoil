"use strict";
function estimateDelay(levels,first,track,range=60){
 const n=levels.length;
 if(n<200||n>1200||!Number.isInteger(first)||!track.length)return null;
 const mask=new Int16Array(n+2*range+1);
 for(const cue of track){
  const a=Math.max(0,Math.round(cue.start/100000)-first+range);
  const b=Math.min(mask.length-1,Math.round(cue.end/100000)-first+range);
  if(a<b){mask[a]++;mask[b]--}
 }
 let total=0;
 for(let i=0;i<mask.length;i++){total+=mask[i];mask[i]=Number(total>0)}
 const sorted=levels.filter(Number.isFinite).sort((a,b)=>a-b);
 if(sorted.length<n*.86)return null;
 const low=sorted[Math.floor(sorted.length*.15)],high=sorted[Math.floor(sorted.length*.85)];
 if(high-low<8||high< -65)return null;
 const energy=levels.map(v=>Number.isFinite(v)?Math.max(0,Math.min(1,(v-low)/(high-low))):NaN);
 function score(shift,from,to){
  let x=0,y=0,xx=0,xy=0,k=0,edges=0;
  for(let i=from;i<to;i++){
   const at=i+range-shift,b=mask[at],a=energy[i];
   if(!Number.isFinite(a))continue;
   if(i>from&&b!==mask[at-1])edges++;
   x+=a;y+=b;xx+=a*a;xy+=a*b;k++
  }
  if(y<.12*k||y>.88*k||edges<3)return -1;
  return (k*xy-x*y)/Math.sqrt(Math.max(1,(k*xx-x*x)*(k*y-y*y)))
 }
 const peaks=[];
 for(let s=-range;s<=range;s++)peaks.push({s,r:score(s,0,n)});
 peaks.sort((a,b)=>b.r-a.r);
 const {s,r}=peaks[0],mid=Math.floor(n/2);
 if(Math.abs(s)===range||r<.55||peaks.some(p=>Math.abs(p.s-s)>5&&p.r>r-.12)||
    score(s,0,mid)<.38||score(s,mid,n)<.38)return null;
 return s*100
}
// Fit movie time -> subtitle time. All measurements are local, in 100 ms bins.
// This worker receives timing intervals only. No subtitle text or site URL.
function fit(points,span){
 if(points.length<3)return null;
 const slopes=[];
 for(const [a,x] of points)for(const [b,y] of points)
  if(b-a>=span*.25)slopes.push((y-x)/(b-a));
 if(!slopes.length)return null;
 const median=a=>a.sort((x,y)=>x-y)[a.length>>1];
 let slope=median(slopes);
 if(Math.abs(slope)>.01)return null;
 if(Math.abs(slope)*span<.16)slope=0;
 const intercept=median(points.map(([t,d])=>d-slope*t));
 const good=points.filter(([t,d])=>Math.abs(d-intercept-slope*t)<=.2);
 if(good.length<Math.max(3,Math.ceil(points.length*.8))||good[0][0]>span*.32||
    good.at(-1)[0]<span*.68||Math.abs(intercept)>30||Math.abs(intercept+span*slope)>30)return null;
 return {intercept,slope,count:good.length}
}
async function analyze(file,track){
 if(!file||file.size>4294967303||!track.length)return null;
 const header=new DataView(await file.slice(0,65536).arrayBuffer());
 const word=i=>header.getUint32(i,true);
 if(word(0)!==0x46464952||word(8)!==0x45564157||word(4)+8!==file.size)throw Error();
 let channels,rate,start,length;
 for(let i=12;i+8<=header.byteLength;){
  const id=word(i),n=word(i+4);i+=8;
  if(i+n>file.size)throw Error();
  if(id===0x20746d66){
   channels=header.getUint16(i+2,true);rate=word(i+4);
   if(n<16||header.getUint16(i,true)!==1||![1,2].includes(channels)||rate<8000||
      rate>48000||rate%10||header.getUint16(i+12,true)!==2*channels||header.getUint16(i+14,true)!==16)throw Error()
  }
  if(id===0x61746164){start=i;length=n;break}
  i+=n+n%2
 }
 if(!rate||!length||length%(channels*2))throw Error();
 const bin=rate*channels/10,bins=Math.floor(length/(2*bin)),span=bins/10;
 if(bins<200||track.at(-1).end/1e6>span+30||track.at(-1).end/1e6<span*.65)return null;
 const width=Math.min(450,bins),windows=bins<800?1:Math.min(11,Math.max(3,Math.floor(bins/390)));
 const matches=[];
 for(let i=0;i<windows;i++){
  const first=windows===1?0:Math.round((bins-width)*i/(windows-1));
  const begin=start+first*bin*2;
  const pcm=new DataView(await file.slice(begin,begin+width*bin*2).arrayBuffer());
  const levels=[];
  for(let j=0;j<width;j++){
   let power=0;
   for(let k=0;k<bin;k++)power+=(pcm.getInt16(2*(j*bin+k),true)/32768)**2;
   levels.push(10*Math.log10(1e-10+power/bin))
  }
  const ms=estimateDelay(levels,first,track,windows===1?60:300);
  if(ms!==null)matches.push([(first+width/2)/10,ms/1000])
 }
 const model=windows===1&&matches.length?{intercept:matches[0][1],slope:0,count:1}:fit(matches,span);
 return model?{...model,span}:null
}
if(typeof document==="undefined"&&typeof self!=="undefined"){
 self.onmessage=async({data})=>{
  try{self.postMessage(await analyze(data.file,data.track))}
  catch{self.postMessage({error:true})}
 }
}
// Called only after the viewer explicitly chooses a reference for this track.
function attachAlignment(track,onChange){
 const input=document.getElementById("reference"),note=document.getElementById("alignmentNote");
 const reset=document.getElementById("resetSync");
 let job=null,timer=null,model=null;
 function clear(){
  job?.terminate();job=null;clearTimeout(timer);model=null;
  reset.hidden=true;note.textContent="";input.value=""
 }
 reset.onclick=()=>{clear();onChange()};
 input.onchange=()=>{
  const file=input.files[0];if(!file)return;
  clear();onChange();
  const times=track().map(({start,end})=>({start,end}));
  if(!times.length){note.textContent="Load matching subtitles first.";return}
  const fail=()=>{clear();note.textContent="Use a 16-bit PCM WAV of the same edition, at least 20 seconds long."};
  try{
   const current=job=new Worker("align.js");
   note.textContent="Matching dialogue and silence locally…";reset.hidden=false;
   timer=setTimeout(fail,30000);
   current.onerror=()=>{if(job===current)fail()};
   current.onmessage=({data})=>{
    if(job!==current)return;
    if(data?.error){fail();return}
    clear();
    if(!data){note.textContent="No consistent match. Check the edition or use manual timing.";return}
    model=data;reset.hidden=false;
    note.textContent="Audio matched · "+data.count+" region"+(data.count===1?"":"s")+" · "+
     Math.round(data.intercept*1000)+" ms initial offset · "+(data.slope*60).toFixed(3)+" s drift per minute. Check playback.";
    onChange()
   };
   current.postMessage({file,track:times})
  }catch{fail()}
 };
 return {clear,subtitle:t=>model?t*(1-model.slope)-model.intercept:t,
  movie:t=>model?(t+model.intercept)/(1-model.slope):t}
}
