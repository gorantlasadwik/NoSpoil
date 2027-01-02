// Independent tests of the exact same policy used by menus and Companion.
import assert from "node:assert/strict";
import fs from "node:fs";
import vm from "node:vm";
const source=fs.readFileSync("web/companion/platforms.js","utf8");
const page=fs.readFileSync("web/companion/companion.js","utf8");
const parser=page.slice(page.indexOf("function movieTitle("),page.indexOf("let intervalStart="));
const {menus,route,label,movieTitle}=vm.runInNewContext(source+"\n"+parser+"\n({...platforms,movieTitle})",{URL});
assert.equal(new Set(menus.map(([name])=>name)).size,12);
let patterns=0;
for(const [name,list] of menus)for(const glob of list){
 const url=new URL(glob.replace("*.","www.").replace("*","film"));
 assert.equal(route(url).name,name);
 assert.ok(route(url).independent);
 url.hostname+=".untrusted.invalid";
 assert.equal(route(url).name,"");
 patterns++
}
for(const region of "com in co.uk de co.jp com.au ca fr it es com.br com.mx nl se pl com.be ie sg ae sa com.tr eg co.za".split(" ")){
 const store="https://www.amazon."+region;
 assert.equal(route(new URL(store+"/gp/video/detail/abc")).name,"Prime Video");
 for(const path of ["/","/gp/orders","/cart?next=/gp/video/","/gp/video-spoof/"]){
  const url=store+path;
  assert.equal(route(new URL(url)).name,"");
  assert.equal(label({title:"Private order",url}),"")
 }
}
const base="https://www.hotstar.com/in/movies/";
const jio="JioHotstar - Watch TV Shows, Movies, Specials, Live Cricket & Football";
const cases=[
 [base+"baaghi-2/1000213089/watch","Watch Baaghi 2 - JioHotstar","Baaghi 2"],
 [base+"watch-me/124893/watch","Watch Watch Me | Disney+ Hotstar","Watch Me"],
 [base+"watch-me/124893/watch","Watch Me - JioHotstar","Watch Me"],
 [base+"baaghi-2/1000213089/watch","Watch Baaghi 2 Full Movie Online - JioHotstar","Baaghi 2"],
 ["https://www.hotstar.com/in/movies/demo/123456","Watch 你好 - JioHotstar","你好"],
 ["https://www.hotstar.com/in/movies/demo/123456","Watch సినిమా - JioHotstar","సినిమా"],
 ["https://hoichoi.tv/en/movies/watch-killbill-society-bengali-movie-on-hoichoi","Watch Killbill Society Full Bengali Movie on Hoichoi","Killbill Society"],
 ["https://hoichoi.tv/movies/watch-tekka-bengali-movie-on-hoichoi","Tekka – Watch Bengali Movie Online | hoichoi","Tekka"],
 [base+"baaghi-2/1000213089/watch?secret=abc#fragment",jio,"baaghi 2"],
 [base+"baaghi-2/1000213089/watch?secret=abc","The Real Name | JioHotstar","The Real Name"],
 ["https://www.hotstar.com/",jio,""],
 ["https://id.hotstar.com/in/movies/example/123456",jio,""],
 ["https://user:pass@www.hotstar.com/in/movies/example/123456",jio,""],
 ["https://www.youtube.com/shorts/abcdefghijk","Shorts - YouTube",""],
 ["https://youtu.be/abcdefghijk","(20) పుస్తకం #Shorts - YouTube","పుస్తకం"],
 ["https://www.youtube.com/watch?v=abcdefghijk","Tears of Steel in 4k - Official Blender Foundation release - YouTube","Tears of Steel"],
 ["https://www.netflix.com/title/12345","Watch RRR (Hindi) | Netflix","RRR"],
 ["https://www.netflix.com/title/12345","Watch Watch Me (2020) | Netflix","Watch Me 2020"],
 ["https://www.primevideo.com/detail/abc","Prime Video: Kalki 2898 AD","Kalki 2898 AD"],
 ["https://www.aha.video/movies/a","Watch Colour Photo (2020) Movie IN Full HD Online or Download Now","Colour Photo 2020"],
 ["https://www.zee5.com/movies/details/a","Watch HanuMan (2024) Full Hanu-Man Movie Online on Zee5","HanuMan 2024"],
 ["https://www.zee5.com/movies/details/a","Watch Film (2024) Full Another Movie Online on Zee5",""],
 ["https://www.jiocinema.com/","JioCinema",""],
 ["https://www.jiocinema.com/","JioCinema - Watch Sports, Movies, Web Series, TV Online in HD Quality",""],
 ["https://www.netflix.com/account","Your membership details | Netflix",""],
 ["https://hoichoi.tv/en","hoichoi - Watch Bengali Movies | Original Web Series",""],
 ["https://hoichoi.tv/about-us","About Us | hoichoi",""],
 ["https://hoichoi.tv/","সত্য সিজন ২ পর্ব ৩ | hoichoi","সত্য S02E03"],
 ["https://www.mxplayer.in/about","Amazon MX Player | About Us",""],
 ["https://www.airtelxstream.in/movies","Watch Full Movies Online in HD – Top Movies on Airtel Xstream Play",""],
 ["https://www.airtelxstream.in/movies/test/id","One - Watch Two Full Movie Online in HD | Airtel Xstream Play",""]
];
for(const slug of ["private-name","account","session-name","abcd123456","010203040507","abcdefgh%40private","name/123456/other","a".repeat(64)]){
 cases.push([base+slug+"/123456/watch",jio,""])
}
for(const [url,title,expected] of cases)assert.equal(movieTitle(label({url,title})),expected,title);
console.log("PASS 12 services,",patterns,"menu patterns, 23 regional stores and",cases.length,"title checks");
