// Shared by the packaged service worker and controller. No host permissions.
"use strict";
const platforms=(()=>{
 const amazon="com in co.uk de co.jp com.au ca fr it es com.br com.mx nl se pl com.be ie sg ae sa com.tr eg co.za".split(" ").map(region=>"amazon."+region);
 const paths=["/gp/video/","/gp/product/video/","/Prime-Video/"];
 const hosts={
  "YouTube":["youtube.com","youtube-nocookie.com","youtu.be"],
  "JioHotstar":["hotstar.com","jiohotstar.com"],
  "Netflix":["netflix.com"],
  "Prime Video":["primevideo.com",...amazon],
  "ZEE5":["zee5.com"],
  "JioCinema":["jiocinema.com"],
  "SonyLIV":["sonyliv.com"],
  "Airtel Xstream Play":["airtelxstream.in","xstreamplay.in"],
  "aha":["aha.video"],
  "hoichoi":["hoichoi.tv"],
  "Sun NXT":["sunnxt.com"],
  "MX Player":["mxplayer.in"]
 };
 const menus=Object.entries(hosts).map(([name,domains])=>[name,domains.flatMap(d=>
   (amazon.includes(d)?paths:["/"]).map(p=>"https://*."+d+p+"*"))]);
 function route(url){
  const host=url.hostname.toLowerCase().replace(/\.$/,"");
  for(const [name,domains] of Object.entries(hosts)){
   if(domains.some(d=>host===d||host.endsWith("."+d))){
    const store=name==="Prime Video"&&!host.endsWith("primevideo.com")&&!paths.some(p=>url.pathname.startsWith(p));
    return {name:store?"":name,independent:true,store}
   }
  }
  // Keep existing restrictions even for an unrecognized regional store.
  return {name:"",independent:/(^|\.)(disneyplus\.com|amazon\.[a-z.]+)$/.test(host),store:false}
 }
 const dub=/\s+\((?:Hindi|Telugu|Tamil|Malayalam|Kannada|Bengali|English|Marathi|Punjabi|Gujarati|Odia)(?: Dubbed)?\)$/i;
 const key=s=>s.toLowerCase().replace(/[^\p{L}\p{N}\p{M}]/gu,"");
 function label(tab){
  const url=new URL(tab.url);
  const {name,store}=route(url);
  if(store||url.username||url.password||!/^https?:$/.test(url.protocol)||typeof tab.title!=="string"||tab.title.length>300)return "";
  const t=tab.title.trim();
  if(!name)return t;
  if(/^\/(?:about(?:-us)?|help|login|signin|account|profile|settings|privacy|terms|support)(?:\/|$)/i.test(url.pathname))return "";
  // Only the public movie-name field. Never use query, fragment, ID or an arbitrary path.
  if(name==="JioHotstar"&&/^(?:Jio ?Hotstar|Disney\+ Hotstar)(?: - Watch TV Shows, Movies, Specials, Live Cricket & Football)?$/i.test(t)){
   if(url.protocol!=="https:"||url.port||!/^(?:www\.)?(?:hotstar|jiohotstar)\.com$/.test(url.hostname))return "";
   const match=url.pathname.match(/^\/(?:in\/)?movies\/([a-z0-9]{1,24}(?:-[a-z0-9]{1,24}){0,11})\/\d{5,14}(?:\/watch)?\/?$/);
   if(!match||!/[a-z]{2}/.test(match[1])||/\d{6}|[0-9a-f]{12}|(?:^|-)(?:account|token|private|login|profile|session)(?:-|$)/.test(match[1]))return "";
   return match[1].replace(/-/g," ")
  }
  if(/(?:^|\s[|–—-]\s)(?:about us|help(?: center)?|privacy policy|terms of use|terms of service|sign up|my orders|watch (?:tv shows|sports|movies|web series),|watch (?:new |full )?(?:hindi |bengali )?movies online|all bengali movies|original web series)(?:\s|$)/i.test(t))return "";
  // After hydration some movie pages replace the brand with a Watch
  // invitation. Preserve a film that actually starts with the word Watch.
  if(name==="JioHotstar"){
   const movie=url.pathname.match(/^\/(?:in\/)?movies\/([a-z0-9-]+)\/\d{5,14}(?:\/watch)?\/?$/i);
   const invite=t.match(/^Watch (.+?)\s+[|–—-]\s+(?:Jio ?Hotstar|Disney\+ Hotstar|Hotstar)$/i);
   if(movie&&invite){
    if(key(movie[1])===key("Watch "+invite[1]))return "Watch "+invite[1];
    return invite[1].replace(/\s+Full Movie Online$/i,"")
   }
  }
  if(name==="hoichoi"&&/^\/(?:en\/)?movies\//.test(url.pathname)){
   const movie=t.match(/^(?:Watch (.+?) Full Bengali Movie on Hoichoi|(.+?) [–—-] Watch Bengali Movie Online \| hoichoi)$/i);
   if(movie)return movie[1]||movie[2]
  }
  return clean(name,t)
 }
 function clean(name,t){
  let m;
  switch(name){
   case "YouTube":
    return t.replace(/\s+in (?:4k|8k|hd)\s+-\s+official [^|<>]{1,70} release(?= - YouTube$)/i,"")
      .replace(/\s+#shorts(?= - YouTube$)/i,"");
   case "Netflix":
    m=t.match(/^Watch (.+?)\s+[|–—-]\s+Netflix$/i);
    if(m)return m[1].replace(dub,"");
    break;
   case "SonyLIV":
    m=t.match(/^(.+) - Watch Full Movie Online(?: in HD)? on Sony ?LIV$/i);
    if(m)return m[1].replace(dub,"");
    break;
   case "Sun NXT":
    m=t.match(/^Watch (.+?) Full Movie Online \| Sun ?NXT(?: OTT)?$/i);
    if(m)return m[1].replace(dub,"");
    break;
   case "aha":
    m=t.match(/^Watch (.+? \((?:19|20)\d\d\)) Movie (?:in (?:Full )?HD )?Online(?: or Download Now)?$/i);
    if(m)return m[1];
    break;
   case "ZEE5":
    m=t.match(/^Watch (.+?) (\((?:19|20)\d\d\)) Full (.+?) Movie Online on Zee ?5$/i);
    if(m)return key(m[1])===key(m[3])?m[1]+" "+m[2]:"";
    break;
   case "Airtel Xstream Play":
    m=t.match(/^(.+?) - Watch (.+?) Full Movie Online(?: in HD)? \| (?:Airtel )?Xstream Play$/i);
    if(m)return key(m[1])===key(m[2])?m[1].replace(/ ((?:19|20)\d\d)$/," ($1)"):"";
    break;
  }
  return t
 }
 return Object.freeze({menus,route,label})
})();
