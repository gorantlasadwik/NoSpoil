chrome.action.onClicked.addListener(tab=>{
 if(Number.isInteger(tab.id)) chrome.windows.create({type:"popup",width:535,height:810,url:chrome.runtime.getURL("companion.html?tab="+tab.id)});
});
