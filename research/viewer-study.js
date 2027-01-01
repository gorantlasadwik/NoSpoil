"use strict";
const $=id=>document.getElementById(id);
const fields=["comprehension","early","comfort","distraction","preference"];
let record=null;
for(const name of fields.slice(2)){
 const select=$(name);
 select.add(new Option("Choose a rating","",true,true));
 for(let i=1;i<=5;i++)select.add(new Option(i===1?"1 · Not at all":i===5?"5 · Very much":String(i),String(i)))
}
function stage(id,title,message){
 for(const name of ["begin","trial","finish"])$(name).hidden=id!==name;
 $("heading").textContent=title;$("progress").textContent=message;
 $("heading").focus()
}
function clear(){
 record=null;$("begin").reset();$("trial").reset();
 stage("begin","Before the first clip","No responses recorded.")
}
$("begin").onsubmit=e=>{
 e.preventDefault();
 if(record||!$("begin").checkValidity())return;
 record={version:"NS-viewer-1",participant:$("session").valueAsNumber,caption_dependent:$("dependent").value==="1",consent:true,responses:[]};
 stage("trial","Clip 1 of 12","Waiting for your first response.")
};
$("trial").onsubmit=e=>{
 e.preventDefault();
 if(!record||record.responses.length>=12||!$("trial").checkValidity())return;
 const order=record.responses.length+1;
 const item={order};
 for(const key of fields)item[key]=Number($(key).value);
 record.responses.push(item);$("trial").reset();
 if(order===12)stage("finish","All clips complete","12 responses ready to save.");
 else stage("trial","Clip "+(order+1)+" of 12","Response "+order+" recorded.")
};
$("save").onclick=()=>{
 if(record?.responses.length!==12)return;
 const a=document.createElement("a");
 a.href=URL.createObjectURL(new Blob([JSON.stringify(record)],{type:"application/json"}));
 a.download="session-"+record.participant+".json";a.click();
 setTimeout(()=>URL.revokeObjectURL(a.href),1500)
};
$("withdraw").onclick=clear;
addEventListener("pagehide",clear);
addEventListener("pageshow",clear);
