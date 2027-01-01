const ready=WebAssembly.instantiate(Uint8Array.from(atob('WASM_DATA'),c=>c.charCodeAt(0)));
self.onmessage=async ({data:{id,request}})=>{
 try{
   const {memory,reserve,process,output}=(await ready).instance.exports;
   const bytes=new TextEncoder().encode(JSON.stringify(request));
   const address=reserve(bytes.length);
   if(!address)throw Error();
   new Uint8Array(memory.buffer,address,bytes.length).set(bytes);
   const length=process();
   const result=JSON.parse(new TextDecoder().decode(new Uint8Array(memory.buffer,output(),length)));
   postMessage({id,result});
 }catch{postMessage({id,result:{error:"worker_unavailable"}})}
}
