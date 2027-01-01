// Use browser-native display names. Do not equate a language code with model support.
(function populate(){
 const codes=["aa", "ab", "ae", "af", "ak", "am", "an", "ar", "as", "av", "ay", "az", "ba", "be", "bg", "bi", "bm", "bn", "bo", "br", "bs", "ca", "ce", "ch", "co", "cr", "cs", "cu", "cv", "cy", "da", "de", "dv", "dz", "ee", "el", "en", "eo", "es", "et", "eu", "fa", "ff", "fi", "fj", "fo", "fr", "fy", "ga", "gd", "gl", "gn", "gu", "gv", "ha", "he", "hi", "ho", "hr", "ht", "hu", "hy", "hz", "ia", "id", "ie", "ig", "ii", "ik", "io", "is", "it", "iu", "ja", "jv", "ka", "kg", "ki", "kj", "kk", "kl", "km", "kn", "ko", "kr", "ks", "ku", "kv", "kw", "ky", "la", "lb", "lg", "li", "ln", "lo", "lt", "lu", "lv", "mg", "mh", "mi", "mk", "ml", "mn", "mr", "ms", "mt", "my", "na", "nb", "nd", "ne", "ng", "nl", "nn", "no", "nr", "nv", "ny", "oc", "oj", "om", "or", "os", "pa", "pi", "pl", "ps", "pt", "qu", "rm", "rn", "ro", "ru", "rw", "sa", "sc", "sd", "se", "sg", "sh", "si", "sk", "sl", "sm", "sn", "so", "sq", "sr", "ss", "st", "su", "sv", "sw", "ta", "te", "tg", "th", "ti", "tk", "tl", "tn", "to", "tr", "ts", "tt", "tw", "ty", "ug", "uk", "ur", "uz", "ve", "vi", "vo", "wa", "wo", "xh", "yi", "yo", "za", "zh", "zu", "yue", "fil", "zh-Hant", "zh-Hans", "pt-BR", "es-419", "sr-Latn", "te-Latn"];
 const english=new Intl.DisplayNames(['en'],{type:'language'});
 const names=codes.map(code=>[code,english.of(code)||code]).sort((a,b)=>a[1].localeCompare(b[1]));
 for(const id of ['language','written','spoken']){
  const select=document.getElementById(id);
  if(!select)continue;
  for(const [code,label] of names)if(!Array.from(select.options).some(o=>o.value===code)){
   select.add(new Option(label+' ('+code+')',code))
  }
 }
})();

// Editor-only script labels. A script is not proof of a spoken language.
const reviewScripts=(()=>{
 const patterns="Telugu Latin Devanagari Bengali Tamil Kannada Malayalam Gujarati Gurmukhi Oriya Sinhala Arabic Hebrew Cyrillic Greek Han Hiragana Katakana Hangul Armenian Georgian Thai Lao Tibetan Myanmar Khmer Ethiopic Syriac Mongolian Thaana Cherokee Tifinagh".split(" ")
  .map(name=>[name,new RegExp("\\p{Script="+name+"}","u")]);
 const fold=s=>s.normalize("NFC").toLowerCase().replace(/[^\p{L}\p{M}\p{N}]+/gu," ").trim();
 const question=/(?:^| )(?:ఎవరు|ఎవరో|ఎవడు|ఎవరీ|evaru|evaro|yevaru|yevaro|evadu|evaroo)(?: |$)/u;
 const marker=/^(?:నా|మన|మా|నీ|మీ|అతనే|ఆమెనే|తనే|naa|mana|maa|mee|athane|aamene|thane)$/u;
 return (c,past=[])=>{
  const scripts=patterns.filter(([,re])=>re.test(c.text)).map(([name])=>name);
  const label=scripts.join(" + ");
  if(!label||c.protected&&c.protected!=="script_review"||!past.length)return label;
  const prev=past.at(-1),q=fold(prev.text),a=fold(c.text);
  if(prev.protected&&prev.protected!=="script_review"||prev.end>c.start||c.start-prev.end>5000000||!/\?\s*$/.test(prev.text)||
     !question.test(q)||/[?!…<>\[\]♪]/.test(c.text)||/[\r\n]/.test(c.text))return label;
  const words=c.text.trim().split(/\s+/u);
  const i=words.findIndex(w=>marker.test(fold(w)));
  if(i<0||i>4||words.length-i<2||words.length-i>3)return label;
  const tail=fold(words.slice(i+1).join(" "));
  if(!tail||a.endsWith(" కాదు")||/\b(?:not|never|kaadu|kadu|ledu|maybe|called|said|went)\b/u.test(a)||
    past.some(p=>(" "+fold(p.text)+" ").includes(" "+tail+" ")))return label;
  return label+" · Possible Telugu answer at word "+(i+1)+". Review only. Timing unchanged."
 }
})();


// Question words, short answer prefixes, and negation/uncertainty markers.
// These are review cues, never language identification or split instructions.
const dialogueReview=(()=>{
 const clean=s=>s.normalize("NFC").toLowerCase().replace(/[^\p{L}\p{M}\p{N}]+/gu," ").trim();
 const rows=[
 ["te","ఎవరు|ఎవరో|ఎవడు|ఎవరీ|ఎవరు చెప్పారు|evaru|yevaru|evaro|yevaro|evadu","నా|మా|మన|నీ|మీ|అది నా|అది మన|ఆ సాక్షి నా|ఆమె నా|అతను నా|అతనే|ఆమెనే|naa|maa|mana|mee","కాదు|కాదేమో|తెలియదు|బహుశా|కాదని|ఎవరో|రాలేదు|లేదు|కావచ్చు|kaadu|kadu|ledu|teliyadu"],
 ["hi","कौन|किसने|किसका|kaun|kisne","मेरी|मेरा|मेरे|वह मेरी|वो मेरी|meri|mera","नहीं|नही|शायद|पता|nahi|nahin"],
 ["ta","யார்|யாரு","என்|எனது|நம்ம|அது என்","இல்லை|தெரியாது"],
 ["kn","ಯಾರು|ಯಾರದು","ನನ್ನ|ನಮ್ಮ|ಅದು ನನ್ನ","ಅಲ್ಲ|ಗೊತ್ತಿಲ್ಲ"],
 ["ml","ആരാണ്|ആര്|ആരാ","എന്റെ|നമ്മുടെ|അത് എന്റെ","അല്ല|അറിയില്ല"],
 ["bn","কে|কারা","আমার|আমাদের","না|জানি|নয়"],
 ["mr","कोण|कोणी","माझी|माझा|माझे|आमची","नाही|नव्हती"],
 ["gu","કોણ|કોણે","મારી|મારો|મારા","નથી|ના"],
 ["pa","ਕੌਣ|ਕਿਸਨੇ","ਮੇਰੀ|ਮੇਰਾ","ਨਹੀਂ"],
 ["ur","کون|کس نے","میری|میرا|وہ میری","نہیں|شاید"],
 ["or","କିଏ","ମୋ|ଆମ","ନୁହେଁ"],
 ["as","কোন","মোৰ|আমাৰ","নহয়"],
 ["ne","को|कसले","मेरो|मेरी|हाम्रो","होइन|थाहा"],
 ["si","කවුද","මගේ|අපේ","නැහැ"],
 ["en","who|whose|whom","my|our|it was|it is|that was|the culprit was|the killer was","not|never|maybe|no|nobody|nothing|someone|perhaps|called|went|said|think|probably|don t|wasn t"],
 ["es","quién|quienes|quiénes","mi|mis|fue|era|es mi","no|nadie|quizás"],
 ["fr","qui","mon|ma|mes|c est|c était","ne|pas|jamais|personne|peut être"],
 ["de","wer|wen|wem","mein|meine|es war|das war","nicht|keine|niemand|vielleicht"],
 ["pt","quem","minha|meu|foi|era","não|ninguém|talvez"],
 ["it","chi","mia|mio|era|è stata|è stato","non|nessuno|forse"],
 ["nl","wie","mijn|het was","niet|geen|niemand"],
 ["sv","vem","min|mitt|det var","inte|ingen"],
 ["da","hvem","min|mit|det var","ikke|ingen"],
 ["no","hvem|kven","min|mi|det var","ikke|ingen|ikkje"],
 ["fi","kuka|kenet","se oli|minun","ei|en"],
 ["is","hver","það var","ekki"],
 ["pl","kto|kogo","moja|mój|to była|to był","nie|nikt"],
 ["cs","kdo","moje|můj|byla to|byl to","ne|nikdo"],
 ["sk","kto","moja|môj|bola to|bol to","nie|nikto"],
 ["ro","cine","era|a fost","nu|nimeni"],
 ["hu","ki","az én|a nővérem|az volt","nem|senki"],
 ["el","ποιος|ποια|ποιοι","ήταν|η δική μου","δεν|κανείς"],
 ["ru","кто|кого","моя|мой|это была|это был|это","не|нет|никто|может"],
 ["uk","хто|кого","моя|мій|це була|це був|це","не|ні|ніхто"],
 ["bg","кой|коя","моята|моят|това беше","не|никой"],
 ["sr","ко|ko","моја|мој|moja|moj","не|ne|niko"],
 ["hr","tko","moja|moj|to je","ne|nitko"],
 ["tr","kim|kimdi","benim|bizim","değil|hayır|bilmiyorum"],
 ["az","kim|kimdir","mənim|bizim","deyil"],
 ["ar","من|مين","إنه|إنها|كان|كانت|إنه أخي|هي|هو","ليس|ليست|لا|لم|ربما"],
 ["fa","چه کسی|کی|کیه","او|این|خواهر|برادر","نه|نیست|نمیدانم"],
 ["he","מי","זה|זו|זאת|זה היה","לא|אולי"],
 ["id","siapa","itu|dia|ternyata","tidak|bukan|mungkin"],
 ["ms","siapa","itu|dia|ialah","tidak|bukan|mungkin"],
 ["fil","sino","ang aking|si|ang","hindi|wala"],
 ["vi","ai","là|đó là|chính là","không|chưa"],
 ["sw","nani","alikuwa|ni|ilikuwa","sio|si|hapana"],
 ["af","wie","my|dit was","nie|niemand"],
 ["ca","qui","la meva|el meu|va ser","no|ningú"],
 ["eu","nor|nork","nire|gure","ez"],
 ["et","kes","minu|see oli","ei"],
 ["lt","kas","mano|tai buvo","ne"],
 ["lv","kas","mana|mans|tas bija","ne"],
 ["hy","ով","իմ|դա","ոչ|չէ"],
 ["ka","ვინ","ჩემი|ეს იყო","არ"],
 ["zh","谁|誰","是我|是他|是她|我的|是","不|没|沒|也许|可能"],
 ["ja","誰|だれ","私の|僕の|それは","ない|違う|かも"],
 ["ko","누구|누가","내|제|우리","아니|몰라"],
 ["th","ใคร","เป็น|คือ|พี่|แม่","ไม่|อาจ"],
 ["km","អ្នកណា","គឺ|ជាអ្នក","មិន"],
 ["lo","ໃຜ","ແມ່ນ","ບໍ່"]
 ];
 const words=s=>s.split("|").map(clean).sort((a,b)=>b.length-a.length);
 const packs=rows.map(([code,q,a,n])=>({code,q:words(q),a:words(a),n:words(n),joined:["zh","ja","ko","th","lo","km"].includes(code)}));
 const has=(text,term,joined)=>joined?text.includes(term):(" "+text+" ").includes(" "+term+" ");
 const endQ=/[?？؟՞፧⸮]\s*$/u,ask=/[?？؟՞፧⸮]/u;
 const permitted=c=>c&&!/^\s*[-–—]/u.test(c.text)&&(!c.protected||c.protected==="script_review")&&c.text.length<=480&&!/[\r\n<>♪♫\[\]]/.test(c.text);
 const deny=/\b(?:never|not|maybe|no|nobody|nothing|perhaps|called|said|went|seems|think|probably|unknown|someone|unsure|guess|wasn t|isn t|don t|no one)\b/u;
 function detect(cues,terms="",language=""){
  const wanted=[...new Set(terms.split(/\r?\n/).map(clean).filter(x=>x.length>1))].slice(0,32);
  const found=[],history=[],seen=new Set();
  const lang=language.split("-")[0],rules=[...packs.filter(p=>p.code===lang),...packs.filter(p=>p.code!==lang)];
  const match=(line,t)=>has(line,t,/[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}\p{Script=Thai}\p{Script=Khmer}\p{Script=Lao}]/u.test(t));
  let lastEnd=0;
  for(let i=0;i<cues.length;i++){
   const c=cues[i],prev=cues[i-1],line=clean(c.text);
   const earlier=history.slice(-8);
   const fresh=wanted.find(t=>!seen.has(t)&&match(line,t));
   for(const term of wanted)if(match(line,term))seen.add(term);
   const overlap=lastEnd>c.start||cues[i+1]?.start<c.end;
   lastEnd=Math.max(lastEnd,c.end);history.push(line);if(history.length>8)history.shift();
   if(overlap||!permitted(c)||!line)continue;
   const parts=c.text.split(ask);
   if(parts.length>2||parts.length===2&&!parts[1].trim())continue;
   const within=parts.length===2;
   const a=within?clean(parts[1]):line;
   if(!a||deny.test(a))continue;
   if(fresh&&match(a,fresh)&&(!within||!match(clean(parts[0]),fresh))){
    found.push({cue:c.id,reason:"first_occurrence",review_only:true});continue
   }
   if(!within&&(!permitted(prev)||!endQ.test(prev.text)||c.start-prev.end>5000000||prev.start<cues[i-2]?.end))continue;
   const q=clean(within?parts[0]:prev.text);
   if(!q||a.length>84||a.split(" ").length>8)continue;
   const qs=rules.filter(p=>p.q.some(t=>has(q,t,p.joined)));
   if(!qs.length){
    // A repeated question frame with only the middle expression changed.
    // No dictionary, translation or pronunciation assumptions.
    if(!rules.some(p=>p.code===lang)){
     const qa=q.split(" "),aa=a.split(" ");
     let first=0,last=0;
     while(qa[first]&&qa[first]===aa[first])first++;
     while(last<Math.min(qa.length,aa.length)-first&&qa.at(-1-last)===aa.at(-1-last))last++;
     const focus=aa.slice(first,aa.length-last).join(" ");
     if(first&&last&&qa.length-first-last===1&&aa.length-first-last<=3&&focus.length>1&&
        qa[0].length>=3&&!earlier.some(t=>has(t,focus,false))){
      found.push({cue:c.id,reason:"repeated_question_frame",review_only:true})
     }
    }
    continue
   }
   const accepts=p=>p.a.find(t=>a.startsWith(t+(p.joined?"":" "))&&a.length>t.length);
   const pair=qs.find(p=>accepts(p))||rules.find(p=>["en","te"].includes(p.code)&&qs.some(x=>["en","te"].includes(x.code))&&accepts(p));
   if(!pair||pair.n.some(n=>has(a,n,pair.joined)))continue;
   const prefix=accepts(pair);
   if(pair.code==="en"){
    // Keep generic English copulas with ordinary complements out of this second queue.
    const head=a.split(" ").at(-1);
    const role=/^(?:sister|brother|mother|father|dad|mum|mom|aunt|uncle|son|daughter|friend|neighbou?r|teacher|principal|doctor|librarian|driver|captain|guard|courier|gardener|mayor|judge|manager|boss|partner|assistant|lawyer|detective|nurse|officer|pilot|president|coach|chef|singer|cousin|husband|wife|witness)$/u;
    const originalAnswer=parts.at(-1).trim();
    const named=/\s\p{Lu}[\p{L}\p{M}'’-]{1,40}[.]?$/u.test(originalAnswer);
    if((!role.test(head)&&!named)||/\b(?:or|and|either|but|if|might|probably|yesterday|today|tonight|monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b/u.test(a)||
       /[.]\s+\p{Lu}/u.test(originalAnswer))continue
   }
   let answer=a.slice(prefix.length).trim();
   if(pair.code==="en")answer=answer.replace(/^(my|our|the|a|an|your) /,"");
   if(!answer||answer.split(" ").length>4||[...earlier,q].some(t=>has(t,answer,pair.joined)))continue;
   // Reject a repeated name even when the rest of the phrase has changed.
   const last=answer.split(" ").at(-1);
   if(last.length>=2&&[...earlier,q].some(t=>has(t,last,pair.joined)))continue;
   found.push({cue:c.id,reason:within?"question_and_answer":"identity_answer",review_only:true})
  }
  return found
 }
 return {detect,codes:rows.map(r=>r[0])}
})();
