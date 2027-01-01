// Reuse one controller per tab, even after the service worker restarts.
const opening=new Set();
async function openCompanion(tab){
 if(!Number.isInteger(tab?.id)||opening.has(tab.id))return;
 opening.add(tab.id);
 try{
  const url=chrome.runtime.getURL("companion.html?tab="+tab.id);
  if(chrome.runtime.getContexts){
   const contexts=await chrome.runtime.getContexts({documentUrls:[url]});
   for(const page of contexts)if(page.windowId>=0){
    try{
     await chrome.windows.update(page.windowId,{focused:true});
     // Re-activating the extension can renew a temporary tab grant lost
     // during navigation. Send only the tab number, never its title or URL.
     await chrome.runtime.sendMessage({kind:"grantRetry",tabId:tab.id}).catch(()=>{});
     return
    }
    catch{/* Window closed between lookup and focus. */}
   }
  }
  await chrome.windows.create({type:"popup",width:535,height:810,url})
 }finally{opening.delete(tab.id)}
}
chrome.action.onClicked.addListener(openCompanion);
// Browser-owned context menu only. Never read the media URL or page contents.
const services={
 "YouTube":["youtube.com","youtube-nocookie.com","youtu.be"],
 "JioHotstar":["jiohotstar.com","hotstar.com","jiocinema.com"],
 "Netflix":["netflix.com"],
 "Prime Video":["primevideo.com","amazon.com","amazon.in","amazon.co.uk","amazon.de","amazon.co.jp","amazon.com.au","amazon.ca","amazon.fr","amazon.it","amazon.es","amazon.com.br","amazon.com.mx"],
 "aha":["aha.video"],"ZEE5":["zee5.com"]
};
const menuIds=new Set(Object.keys(services).map(name=>"nosp:"+name));
chrome.runtime.onInstalled.addListener(()=>{
 chrome.contextMenus.removeAll(()=>{
  for(const [name,hosts] of Object.entries(services)){
   const patterns=hosts.flatMap(h=>h.startsWith("amazon.")?
    ["/gp/video/*","/gp/product/video/*","/Prime-Video/*"].map(path=>"https://*."+h+path):
    ["https://*."+h+"/*"]);
   chrome.contextMenus.create({id:"nosp:"+name,title:"Open NoSpoil for "+name,
    contexts:["video","page","frame"],documentUrlPatterns:patterns})
  }
 })
});
chrome.contextMenus.onClicked.addListener((event,tab)=>{
 if(menuIds.has(event.menuItemId))openCompanion(tab)
});
