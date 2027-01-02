// Use browser-native display names. Do not equate a language code with model support.
(function populate(){
 if(typeof document==="undefined")return;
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
 const fold=s=>s.normalize("NFKC").toLowerCase().replace(/[\u200c\u200d\u0640\u064b-\u065f\u0670\u200e\u200f\u061c]/gu,"").replace(/[^\p{L}\p{M}\p{N}]+/gu," ").trim();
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
    past.some(p=>(" "+fold(p.text)+" ").includes(" "+tail+" "))||
    !dialogueReview.detect([...past,c],"","te").some(f=>f.cue===c.id))return label;
  return label+" · Possible Telugu answer at word "+(i+1)+". Review only. Timing unchanged."
 }
})();


// Question words, short answer prefixes, and negation/uncertainty markers.
// These are review cues, never language identification or split instructions.
const dialogueReview=(()=>{
 const clean=s=>s.normalize("NFKC").toLowerCase().replace(/[\u200c\u200d\u0640\u064b-\u065f\u0670\u200e\u200f\u061c]/gu,"").replace(/[^\p{L}\p{M}\p{N}]+/gu," ").trim();
 const rows=[
 ["te","ఎవరు|ఎవరో|ఎవడు|ఎవరీ|అతనెవరు|ఆమెవరు|ఎవరున్నారు|వచ్చిందెవరు|గెలిచిందెవరు|చూసిందెవరు|చేసిందెవరు|చెప్పిందెవరు|చంపిందెవరు|దొంగిలించిందెవరు|పిలిచిందెవరు|వచ్చినదెవరు|వచ్చినవారెవరు|అదెవరు|ఎవరది|ఎవరిది|ఎవరతను|ఎవరామె|ఎవరు చెప్పారు|evaradi|yevaradi|evaru ra|evaru|yevaru|evaro|yevaro|evadu","నా|మా|మన|నీ|మీ|అది నా|అది మా|అది మన|ఆ సాక్షి నా|ఆ సాక్షి మా|హంతకుడు మా|హంతకుడు నా|హంతకుడు మన|నిందితుడు మా|నిందితుడు మన|నిందితుడు నా|దొంగ మా|దొంగ నా|విజేత మా|విజేత నా|విజేత మన|ఆమె నా|ఆమె మా|అతను నా|అతను మా|తను నా|తను మా|అతనే|ఆమెనే|తనే|naa|maa|mana|mee|adi naa|adi maa|aame naa|athanu maa|tanu naa","కాదు|కాదేమో|తెలియదు|బహుశా|కాదని|ఎవరో|రాలేదు|లేదు|కావచ్చు|kaadu|kadu|ledu|teliyadu"],
 ["hi","कौन|किसने|किसका|kaun|kisne","मेरी|मेरा|मेरे|वह मेरी|वो मेरी|वो मेरा|वह मेरा|वो मेरे|meri|mera","नहीं|नही|शायद|पता|nahi|nahin"],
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
 ["en","who|whose|whom|which of them|which team member|which suspect|which one of them","my|our|it was|it is|that was|the culprit was|the killer was|the thief was|the winner was|the witness was|the caller was|the signer was|the visitor was|the driver was|the author was|the suspect was|the informant was|the forger was|the sender was|the spy was|the murderer was|your father is|your mother is|your brother is|your sister is","not|never|maybe|no|nobody|nothing|someone|perhaps|called|went|said|think|probably|don t|wasn t"],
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
 ["lo","ໃຜ","ແມ່ນ","ບໍ່"],
 ["am","ማን","የእኔ","አይደለም"],
 ["be","хто","мая|мой|гэта быў","не|ніхто"],
 ["bs","ko","moja|moj|to je","nije|ne|niko"],
 ["sl","kdo","moja|moj|to je","ni|ne|nihče"],
 ["mk","кој|која","мојата|мојот|тоа беше","не|никој"],
 ["kk","кім","менің|бұл","емес|білмеймін|жоқ"],
 ["ky","ким","менин|бул","эмес|билбейм|жок"],
 ["ku","kî|kê","ew|ev","ne|nizanim"],
 ["mn","хэн","миний|манай","биш|үгүй"],
 ["my","ဘယ်သူ","ကျွန်တော့်|ကျွန်မရဲ့","မဟုတ်|မသိ"],
 ["sq","kush","motra|vëllai|ishte","nuk|jo|askush"],
 ["tg","кӣ|кист","ин|ӯ","нест|намедонам"],
 ["tk","kim","meniň|ol","däl|ýok"],
 ["tt","кем","минем|бу","түгел|белмим"],
 ["ba","кем","минең|был","түгел|белмәйем"],
 ["uz","kim","mening|bu","emas|yo‘q|bilmayman"],
 ["yue","邊個|边个","係|系","唔|冇"],
 ["ga","cé","mo|bhí sé|ba é|ba í","ní|níor|níl"],
 ["cy","pwy","fy|dyna","ddim|nac"],
 ["eo","kiu","mia|estis","ne|neniu"],
 ["gl","quen","a miña|o meu|foi","non|ninguén"],
 ["mt","min","kien|kienet","mhux|ma"],
 ["lb","wien","meng|mäin|et war","net|keen"],
 ["fy","wa","myn|it wie","net|nimmen"],
 ["ha","waye|wace|wa","ɗan|yar|ita ce|shi ne","ba|babu"],
 ["yo","ta|tani","arábìnrin|òun ni","kò|rárá"],
 ["ig","onye","ọ bụ|nwanne","abụghị|mba"],
 ["zu","ubani|ngubani","ngu|udadewethu|ngumfowethu","akuyena|cha"],
 ["so","yaa|kuma","waa|walaashay","ma|maya"],
 ["rw","nde","ni|mushiki","si|oya"],
 ["mi","wai","ko|tōku|taku","kāore|kāhore"],
 ["sm","ai","o loʻu|o laʻu|o","leai|e lē"],
 ["mg","iza","i|ny","tsy|tsia"],
 ["ps","څوک","زما|هغه","نه|ندی|نشته"],
 ["sd","ڪير","منهنجو|منهنجي","نه|ناهي"],
 ["sa","कः|का","मम|सा","न|नहि"],
 ["bo","སུ","ངའི|ང་ཡི","མིན|མེད"],
 ["tl","sino","si|ang aking","hindi|wala"],
 ["jv","sapa","iku|adhiku|mbakku","ora|dudu"],
 ["su","saha","éta|anjeunna","henteu|sanes"],
 ["ug","كىم","مېنىڭ|بۇ","ئەمەس|ياق"],
 ["gd","cò","mo|b e|b i","chan|cha"],
 ["nb","hvem","min|det var","ikke|ingen"],
 ["nn","kven","min|det var","ikkje|ingen"]
 ];
 const words=s=>[...new Set(s.split("|").map(clean).filter(Boolean))].sort((a,b)=>b.length-a.length);
 const joinedText=/[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}\p{Script=Thai}\p{Script=Khmer}\p{Script=Lao}\p{Script=Myanmar}]/u;
 const packs=rows.map(([code,q,a,n])=>({code,q:words(q),a:words(a),n:words(n),joined:["zh","yue","ja","ko","th","lo","km","my"].includes(code)}));
 const has=(text,term,joined)=>joined?text.includes(term):(" "+text+" ").includes(" "+term+" ");
 const match=(line,t)=>has(line,t,joinedText.test(t));
 const ask=/[?？؟՞፧⸮‽]/u;
 const endQ=/[?？؟՞፧⸮‽][”’»"』」]*\s*$/u;
 const permitted=c=>c&&!/^\s*[-–—]/u.test(c.text)&&(!c.protected||c.protected==="script_review")&&c.text.length<=480&&!/[\r\n<>♪♫\[\]]/.test(c.text);
 const uncertain=/\b(?:never|not|maybe|no|nobody|nothing|perhaps|called|said|went|seems|think|probably|unknown|someone|unsure|guess|wasn t|isn t|don t|no one|kaadhu|kadhu|kaadu|kadu|anukunta|emo|kavachu|telidu|ledu|ledhu)\b/u;
 const teUncertain=/(?:^| )(?:కా?దు|కాద|కావచ్చ|తెలీదు|తెలియదు|ఉండొచ్చు|లేదు|లేద|అనుకుంట|చెప్పి|అడిగి|బహుశా|అయితే|అనిపిస్త|ఎవరో|లేక|లేదా|అన్నాడు|అన్నారు|ఏమో)/u;
 const role=/^(?:sister|brother|mother|father|dad|mum|mom|aunt|uncle|son|daughter|friend|neighbou?r|teacher|principal|doctor|librarian|driver|captain|guard|courier|gardener|mayor|judge|manager|boss|partner|assistant|lawyer|detective|nurse|officer|pilot|president|coach|chef|singer|cousin|husband|wife|witness|grandmother|grandfather|grandma|grandpa|twin|colleague|roommate|flatmate|housemate|landlord|landlady|stepfather|stepmother|stepsister|stepbrother|stepdaughter|stepson|stepdad|stepmom|classmate|sibling)$/u;
 const ordinary=/\b(?:midnight|noon|may|london|delhi|mumbai|paris|berlin|hyderabad|surprise|team|honor|apparently|or|and|either|but|if|might|probably|yesterday|today|tonight|tomorrow|monday|tuesday|wednesday|thursday|friday|saturday|sunday|autumn|fall|winter|spring|summer|christmas|easter|thanksgiving|halloween|diwali|eid|ramadan|january|february|march|april|june|july|august|september|october|november|december|in|at|on|under|to|from|with|by|for|near|behind|looks|lives|works|wants|knows|saw|asked|told|called|left|going|thinks|used|says|could|would)\b/u;
 // For possessives and broad copulas, require evidence that the reply identifies a person.
 // The editable watch list remains available for names and spellings outside these sets.
 const people={
  nl:"broer zus zuster vader moeder papa mama oom tante dochter zoon vriend vriendin vrouw man echtgenoot broer buurman buurvrouw collega chef leraar arts chauffeur getuige dader",
  pl:"brat siostra ojciec mama matka tata dziadek babcia wujek ciocia córka syn mąż żona przyjaciel przyjaciółka kolega koleżanka sąsiad sąsiadka kierowca lekarz nauczyciel szef świadek",
  fi:"sisko veli äiti isä setä täti serkku poika tytär äitini isäni veljeni siskoni puoliso aviomies vaimo ystäväni ystävä kaveri naapuri opettaja lääkäri kuljettaja",
  tr:"ablam ağabeyim abim kardeşim annem babam teyzem amcam dayım halam kuzenim oğlum kızım eşim arkadaşım komşum meslektaşım öğretmenim doktorum patronum",

  te:"అక్క అక్కయ్య చెల్లి చెల్లెలు చెల్లాయి తమ్ముడు అన్న అన్నయ్య తల్లి అమ్మ అమ్మా నాన్న తండ్రి బాబాయి మామ మామయ్య అత్త అత్తయ్య పిన్ని పెద్దమ్మ పెద్దనాన్న చిన్నాన్న అమ్మమ్మ నానమ్మ తాత తాతయ్య సోదరి సోదరుడు కొడుకు కుమారుడు కూతురు కుమార్తె భర్త భార్య బావ మరదలు వదిన స్నేహితుడు స్నేహితురాలు మిత్రుడు మిత్రురాలు స్నేహితులు బంధువు చుట్టం పొరుగువాడు అమ్మాయి అబ్బాయి టీచర్ గురువు డ్రైవర్ డాక్టర్ వైద్యుడు ప్రిన్సిపాల్ మేనేజర్ ఫ్రెండ్ బాస్ సహచరుడు సహచరురాలు సాక్షి హంతకుడు నిందితుడు దొంగ అధికారి akka akke akkayya anna annayya annaya annayye chelli chellelu chellili thammudu tammudu amma nanna naanna mavayya mamayya pinni babai bava sodari snehithudu snehitudu",
  hi:"पिता पिताजी पापा माँ मां मम्मी माता भाई भैया बहन बहना दीदी दादी दादा चाची चाचा मामा मामी मौसी नाना नानी बेटा बेटी पति पत्नी दोस्त मित्र साथी सहेली शिक्षक शिक्षिका डॉक्टर वकील चालक ड्राइवर नौकर मालिक पड़ोसी गवाह अपराधी चोर कातिल behen bahan bhai dost maa papa",
  ta:"அக்கா தங்கை அண்ணன் அண்ணா தம்பி அம்மா அப்பா அன்னை தாய் தந்தை மகன் மகள் கணவர் மனைவி நண்பன் நண்பர் தோழி மாமா சகோதரி சகோதரன் பாட்டி தாத்தா ஆசிரியர் சாட்சி",
  kn:"ಅಕ್ಕ ತಂಗಿ ಅಣ್ಣ ತಮ್ಮ ಅಮ್ಮ ತಂದೆ ತಾಯಿ ಅಪ್ಪ ಸಹೋದರ ಸಹೋದರಿ ಸ್ನೇಹಿತ ಗೆಳೆಯ ಮಗಳು ಮಗ ಹೆಂಡತಿ ಗಂಡ ಅಜ್ಜ ಅಜ್ಜಿ ಶಿಕ್ಷಕ ಸಾಕ್ಷಿ",
  ml:"അച്ഛൻ അമ്മ സഹോദരി സഹോദരൻ ചേട്ടൻ അനിയൻ അനിയത്തി ചേച്ചി മകൻ മകൾ ഭാര്യ ഭർത്താവ് സുഹൃത്ത് കൂട്ടുകാരൻ അമ്മാവൻ സാക്ഷി",
  bn:"ভাই দাদা বাবা মা বোন দিদি বন্ধু বান্ধবী ছেলে মেয়ে স্বামী স্ত্রী কাকা চাচা মামা দাদু শিক্ষক ডাক্তার সাক্ষী",
  fr:"sœur soeur frère mère père papa maman oncle tante cousine cousin fils fille nièce neveu amie ami femme mari voisin voisine collègue chef patron professeur médecin témoin garde conducteur chauffeur docteur inspecteur",
  es:"hermana hermano madre padre papá mamá tía tío prima primo hija hijo abuela abuelo esposa esposo mujer marido amiga amigo vecina vecino compañera compañero novia novio jefe jefa profesor profesora médico doctora doctor testigo guardia conductor culpable",
  pt:"irmã irmão mãe pai mamãe papai tio tia prima primo filha filho avô avó amigo amiga vizinho vizinha esposa marido mulher colega chefe professor professora médico doutor motorista testemunha guarda",
  it:"sorella fratello madre padre mamma papà zio zia cugino cugina figlio figlia nonno nonna moglie marito amica amico vicino vicina collega capo professore dottore testimone guardia",
  de:"schwester bruder mutter vater mama papa tante onkel sohn tochter großmutter großvater oma opa freund freundin frau mann nachbar nachbarin kollege kollegin chef lehrer arzt fahrer zeuge täter",
  ru:"сестра брат мама мать отец папа бабушка дедушка тётя тетя дядя дочь сын жена муж друг подруга сосед соседка коллега учитель врач водитель свидетель начальник",
  ar:"أخي اختي أختي اخي أخوك أمي امي أبي ابي والدي والدتي ابني ابنتي عمي عمتي خالي خالتي جدي جدتي زوجي زوجتي صديقي صديقتي جاري زميلي الطبيب السائق الشاهد القاتل",
  ja:"姉 妹 父 母 弟 兄 息子 娘 祖父 祖母 叔父 叔母 父親 母親 両親 家族 お父さん お母さん お姉さん お兄さん 友達 友人 彼氏 彼女 夫 妻 先生 上司 同僚 隣人 医者 犯人",
  zh:"姐姐 哥哥 妹妹 弟弟 妈妈 媽媽 爸爸 母亲 母親 父亲 父親 姐 哥 弟 妹 妈 媽 爸 儿子 兒子 女儿 女兒 爷爷 奶奶 外公 外婆 叔叔 阿姨 朋友 同事 同学 同學 老师 老師 邻居 鄰居 妻子 丈夫 医生 醫生 司机 司機 凶手",
  ko:"동생 누나 형 언니 오빠 여동생 남동생 어머니 아버지 엄마 아빠 할머니 할아버지 이모 삼촌 아들 딸 남편 아내 친구 선생님 동료 범인"
 };
 const identities=new Map(Object.entries(people).map(([code,s])=>[code,new Set(clean(s).split(" "))]));
 const kin=[
  "sister sisters అక్క అక్కే చెల్లెలు చెల్లి చెల్లే సోదరి akka akke chelli बहन दीदी behen அக்கா தங்கை ಅಕ್ಕ ತಂಗಿ സഹോദരി ചേച്ചി അനിയത്തി বোন দিদি hermana irmã sœur soeur sorella schwester сестра أختي اختي 姉 妹 姐姐 妹妹 누나 언니 여동생",
  "brother brothers అన్న అన్నయ్య అన్నయ్యే తమ్ముడు తమ్ముడే సోదరుడు annayya annayye thammudu thammude tammudu tammude भाई भैया bhai அண்ணன் தம்பி ಅಣ್ಣ ತಮ್ಮ സഹോദരൻ ചേട്ടൻ അനിയൻ ভাই দাদা hermano irmão frère fratello bruder брат أخي اخي 兄 弟 哥哥 弟弟 형 오빠 남동생",
  "mother mom mum అమ్మ అమ్మే తల్లి amma माँ मां माता அம்மா ಅಮ್ಮ അമ്മ মা madre mãe mère mutter мама أمي امي 母 妈妈 媽媽 엄마 어머니",
  "father dad నాన్న నాన్నే తండ్రి nanna naanna पिता पिताजी पापा அப்பா ಅಪ್ಪ ತಂದೆ അച്ഛൻ বাবা padre pai père vater папа отец أبي ابي 父 爸爸 아빠 아버지"
 ].map(s=>s.split(" "));
 const family=new Map(kin.flatMap(group=>group.map(s=>[s,group])));
 // A capitalized status or placeholder in a title-cased subtitle is
 // not reliable evidence of a person's name.
 const statusWord=/(?:^| )(?:very|extremely|dangerous|quiet|muy|peligros[oa]|très|dangereux|dangereuse|sehr|gefährlich|muito|perigos[oa]|molto|pericolos[oa]|unknown|not|yet|nobody|someone|anyone|unidentified|identified|anonymous|somebody|unsure|unavailable|absent|missing|unconscious|present|dead|alive|tired|arrested|lost|caught|gone|here|there|possibly|apparently|free|innocent|guilty|found|released|wanted|still|under|only|outside|home|unbekannt|gefasst|verhaftet|inconnue?|arrêté[e]?|desconocid[oa]|detenid[oa]|sconosciut[oa]|desconhecid[oa]|an[oó]nim[oa])(?: |$)/u;
 const nameShape=/^(?:\p{Lu}[\p{L}\p{M}'’-]{1,40})(?:\s+\p{Lu}[\p{L}\p{M}'’-]{1,40})?$/u;
 function personEvidence(code,answer,raw){
  const lex=identities.get(code);
  if(!lex)return true;
  const tokens=answer.split(" ");
  const end=tokens.at(-1);
  const named=raw.replace(/[.!。！।…]+$/u,"").split(/\s+/u).slice(-tokens.length).join(" ");
  if(code==="te"){
   if(tokens.length>2||/(?:కావొచ్చు|ఉండవచ్చు|కావచ్చు|కాద|తుంది|తాడు|తారు|చ్చింది|చ్చాడు|వచ్చారు|న్నారు|పోయింది|అంటోంది|అంది|అన్నాడు|వస్తున్న|కుంటున్న|kademo|anukunt|kaavach|ostundi|vastundi|vastadu|vachch)/u.test(answer))return false;
   if(lex.has(end)||role.test(end)||end.endsWith("ే")&&lex.has(end.slice(0,-1)))return true;
   if(end.endsWith("ే")&&lex.has(end.slice(0,-1)+"ు"))return true;
   if(tokens.length===2&&lex.has(tokens[0])&&end==="గారు")return true;
   if(tokens.length===2&&lex.has(tokens[0])&&!/(?:వయసు|పని|పేరు|ఇల్లు|భోజనం|కారు|ఫోన్|పుస్తకం|బండి|సంచి|బ్యాగు|వస్తువు|బట్టలు|దుకాణం|వెళ్ళ|వెళ్ల|క్కడ|తున్న|న్నారు|న్నది|తుంది|పోయ|లేడు|మాట|లేదు|తాడు|[ిీ]ంది|ాడు|ారు)/u.test(end)&&/^\p{Script=Telugu}[\p{Script=Telugu}\p{M}]+$/u.test(end))return true;
  }
  if(code==="ja")return lex.has(answer.replace(/(?:です|だ|でした|だった)$/u,""));
  if(code==="ko")return lex.has(answer.replace(/(?:이야|야|입니다|이에요|예요|이다)$/u,""));
  if(code==="zh")return lex.has(answer.replace(/^的/u,""));
  if(lex.has(end))return true;
  if(code==="de"&&/^(?:meine?|unsere?) /u.test(clean(raw)))return false;
  return nameShape.test(named)&&!/^(?:\p{Lu}{2,}|Christmas|Easter|Thanksgiving|Halloween|Diwali|Eid|Ramadan|New Year)$/u.test(named);
 }
 const filler={
  te:"or|and|said|cheppindi|cheppadu|gaa|gaani|ledu|vachindi|vachadu",
  hi:"ने कहा|कहती है|पता नहीं|हो सकता|या",ta:"இருக்கலாம்|அல்லது",es:"una|un|ayer|hoy|o|pero|tal vez|dijo|creo|por|en",
  fr:"non|ou|hier|demain|a dit|je crois|pour|que",de:"oder|gestern|heute|morgen|aber|ich glaube|sagte|nur|im|am",
  pt:"ontem|hoje|ou|talvez|uma|um|disse",it:"ieri|oggi|forse|oppure|disse",ar:"يوم|يوما|امس|أمس|أو|او|قال|قالت",
  ja:"と思|らしい|なのか|じゃなく|たぶん|でしょう|だろう",ko:"아마|같아|것 같|또는",zh:"昨天|今天|或者|还是|聽說|听说|说的|应该|我猜",ru:"или|вчера|сегодня|кажется"
 };
 for(const p of packs)if(filler[p.code])p.n.push(...words(filler[p.code]));
 // Short question tokens can be ordinary words in a different language.
 const ambiguous=new Set(["ko","ki","ka","ta","wa","ai","min","man","ke","kim","whoever","da","ma","si","mi","no","kaun"]);
 const prefixFor=(rule,a)=>rule.a.find(t=>a.startsWith(t+(rule.joined?"":" "))&&a.length>t.length);
 const visibleQ=s=>s.replace(/[\u200e\u200f\u061c]/gu,"").replace(/([;;])(?=[”’»"』」]*\s*$)/u,
  m=>/\p{Script=Greek}/u.test(s)?"?":m);
 // A declaration can resolve a mystery without a preceding question. Require
 // a specific role and a short, affirmative identification. Keep the original
 // grapheme sequence for the editor. Never treat the match as a word onset.
 const disclosures=[
  ["hi",/^(?:असली )?(?:हत्यारा|हत्यारिन|कातिल|चोर|गद्दार)\s+/u],
  ["ta",/^(?:கொலையாளி|திருடன்|துரோகி)\s+/u],
  ["kn",/^(?:ಕೊಲೆಗಾರ|ಕಳ್ಳ|ದ್ರೋಹಿ)\s+/u],
  ["ml",/^(?:കൊലയാളി|കള്ളൻ|വഞ്ചകൻ)\s+/u],
  ["bn",/^(?:খুনি|হত্যাকারী|চোর)\s+/u],
  ["ru",/^(?:убийца|предатель|вор)\s+[—–-]\s+/iu],
  ["ar",/^(?:القاتل|القاتلة|اللص|الخائن) (?:هو|هي)\s+/u],
  ["zh",/^(?:凶手|兇手|叛徒|内鬼|內鬼)(?:就是|是)/u],
  ["ja",/^(?:犯人|裏切り者|殺人犯)は/u],
  ["ko",/^(?:범인은|살인자는|배신자는)\s+/u],
  ["en",/^(?:the (?:real )?(?:killer|murderer|culprit|traitor|mastermind|impostor|mole|thief) (?:is|was)|your real (?:mother|father) is)\s+/iu],
  ["te",/^(?:అసలు |నిజమైన )?(?:హంతకుడు|హంతకురాలు|ద్రోహి|దొంగ|నిందితుడు|కిల్లర్|killer|hantakudu|hanthakudu|donga)(?: అంటే| is| was)?\s+/iu],
  ["es",/^(?:el (?:asesino|culpable|traidor)|la (?:asesina|culpable|traidora)) (?:es|era|fue)\s+/iu],
  ["fr",/^(?:le (?:tueur|coupable|traître)|la (?:tueuse|coupable)) (?:est|était)\s+/iu],
  ["de",/^(?:der (?:mörder|täter|verräter)|die (?:mörderin|täterin)) (?:ist|war)\s+/iu],
  ["pt",/^(?:o (?:assassino|culpado|traidor)|a (?:assassina|culpada)) (?:é|era|foi)\s+/iu],
  ["it",/^(?:l['’]assassin[oa]|il (?:colpevole|traditore)) (?:è|era)\s+/iu]
 ];
 // Closed lists of kinship nouns. A copula by itself is insufficient
 // evidence of identity, especially in scripts without capitalization.
 const possessive={
  hi:/^(?:मेरा|मेरी|मेरे|हमारा|हमारी|हमारे) /u,ta:/^(?:என்|எனது|எங்கள்) /u,
  kn:/^(?:ನನ್ನ|ನಮ್ಮ) /u,ml:/^(?:എന്റെ|നമ്മുടെ) /u,bn:/^(?:আমার|আমাদের) /u,
  es:/^(?:mi|nuestro|nuestra) /u,fr:/^(?:ma|mon|notre) /u,de:/^(?:meine?|unsere?) /u,
  pt:/^(?:meu|minha|nosso|nossa) /u,it:/^(?:mia|mio|nostra|nostro) /u,
  ru:/^(?:мой|моя|наш|наша) /u,ar:/^(?=.)/u,ja:/^(?:私の|僕の|俺の)/u,
  zh:/^我(?:的)?/u,ko:/^(?:내|우리|제) /u
 };
 function kinship(code,value){
  // Allow an English/Telugu setup with a native-script answer.
  const languages=code==="en"||code==="te"?["hi","ta","kn","ml","bn"]:[code];
  for(const lang of languages){
   const prefix=possessive[lang];
   if(!prefix?.test(value))continue;
   let noun=value.replace(prefix,"");
   if(lang==="hi")noun=noun.replace(/ (?:है|हैं|था|थी|थे)$/u,"");
   if(lang==="ja")noun=noun.replace(/(?:です|だ|だった|でした)$/u,"");
   if(lang==="ko")noun=noun.replace(/(?:이야|야|입니다|이에요)$/u,"");
   if(identities.get(lang)?.has(noun)&&(family.has(noun)||noun==="동생"))return noun
  }
  return null
 }
 const koreanEnd=/^(?:이야|야|입니다|이에요|은|는|을|를|가|이|에게|도|의)$/u;
 function mentioned(line,term){
  if(match(line,term))return true;
  return /^\p{Script=Hangul}+$/u.test(term)&&line.split(" ").some(t=>t.startsWith(term)&&koreanEnd.test(t.slice(term.length)))
 }
 // A family member can be the setup, with the plot role at the end.
 // Require a whole declarative sentence, including a known possessor and
 // family noun. Retain the role's original spelling for grapheme selection.
 const finalRoles=[
  ["en",/\s+(?:is|was)\s+(the (?:real )?(?:killer|murderer|thief|traitor|culprit|mastermind|impostor|mole))$/iu],
  ["te",/\s+((?:అసలు |నిజమైన )?(?:హంతకుడు|హంతకురాలు|ద్రోహి|దొంగ|కిల్లర్)|(?:the )?(?:killer|traitor|thief|murderer))$/iu],
  ["hi",/\s+(?:ही\s+)?((?:असली )?(?:कातिल|हत्यारा|चोर|गद्दार) (?:है|था|थी))$/u],
  ["ta",/\s+(?:தான்\s+)?(கொலையாளி|திருடன்|துரோகி)$/u],
  ["kn",/\s+(ಕೊಲೆಗಾರ|ಕಳ್ಳ|ದ್ರೋಹಿ)$/u],
  ["ml",/\s+(കൊലയാളി|കള്ളൻ|വഞ്ചകൻ)$/u],
  ["bn",/\s+(খুনি|হত্যাকারী|চোর)$/u],
  ["es",/\s+(?:es|era|fue) (el (?:asesino|culpable|traidor)|la (?:asesina|culpable|traidora))$/iu],
  ["fr",/\s+(?:est|était) (le (?:tueur|coupable|traître)|la (?:tueuse|coupable))$/iu],
  ["de",/\s+(?:ist|war) (der (?:Mörder|Täter|Verräter)|die (?:Mörderin|Täterin))$/iu],
  ["pt",/\s+(?:é|era|foi) (o (?:assassino|culpado|traidor)|a (?:assassina|culpada))$/iu],
  ["it",/\s+(?:è|era) (l['’]assassin[oa]|il (?:colpevole|traditore)|la colpevole)$/iu],
  ["ru",/\s+[—–-]\s+(убийца|предатель|вор)$/iu],
  ["ar",/\s+(?:هو|هي) (القاتل|القاتلة|اللص|الخائن)$/u],
  ["zh",/(?:就是|是)(凶手|兇手|叛徒|内鬼|內鬼)$/u],
  ["ja",/[がは]((?:犯人|裏切り者|殺人犯)(?:です|だ|でした|だった)?)$/u],
  ["ko",/[이가은는]\s+((?:범인|살인자|배신자)(?:이야|입니다|이에요|이다))$/u]
 ];
 function finalRole(value){
  for(const [code,pattern] of finalRoles){
   const m=pattern.exec(value);
   if(!m)continue;
   const prefix=value.slice(0,m.index);
   if(!prefix||/[^\p{L}\p{M}\u200c\u200d ]/u.test(prefix))return null;
   const subject=clean(prefix);
   if(code==="en"||code==="te"){
    const who=/^(?:my|our|his|her|your|నా|మా|మన|మీ|నీ|maa|naa|mana|mee) (\S+)$/u.exec(subject)?.[1];
    if(!family.has(who))continue;
    // English without a verb can just be an address or a title.
    if(code==="te"&&/^[a-z ]+$/iu.test(value)&&!/^(?:maa|naa|mana|mee) /u.test(subject))continue;
    return {code,who,raw:m[1],plotRole:m[1]}
   }
   const who=kinship(code,subject);
   if(who)return {code,who,raw:m[1],plotRole:m[1]}
  }
  return null
 }
 function disclosure(text){
  const value=text.trim().replace(/[.!。！।]+$/u,"");
  for(const [code,pattern] of disclosures){
   const head=value.match(pattern)?.[0];
   if(!head)continue;
   const raw=value.slice(head.length),a=clean(raw);
   if(!a||statusWord.test(a)||ordinary.test(a)||uncertain.test(a)||teUncertain.test(a))return null;
   const noun=kinship(code,a);
   if(noun)return {code,who:noun,raw,plotRole:head};
   const relationship=/^(my|our|your|his|her|the|నా|మా|మన|నీ|మీ|naa|maa|mana|mee) (.+)$/u.exec(a);
   let who=relationship?.[2]||a;
   if(relationship){
    if(relationship[1]==="the"&&!role.test(who))return null;
    const lex=identities.get("te");
    if(who.endsWith("ే")&&!family.has(who)){
     const stem=who.slice(0,-1);
     who=[stem,stem+"ు"].find(s=>lex.has(s)||family.has(s))||who
    }
    if(!role.test(who)&&!family.has(who)&&!lex.has(who))return null;
   }else if(/^(?:last|now|finally|already|also|just|really|always|still|currently|again|only|reported|missing|mort|morte|muerto|muerta|tot|morto|morta)(?: |$)/u.test(a)){
    return null
   }else if(!nameShape.test(raw)||/^\p{Lu}{2,}$/u.test(raw)||
     /^(?:a|an|the|he|she|it|they|you|we|this|that|here|there|back|alive|dead|gone|missing|free|innocent|guilty|caught|arrested|another|still|real|right|wrong|home|out|one|me|us|him|her|none|everyone|anyone|somebody|secret|unknown|mystery|unidentified|undercover|possibly|apparently|maybe|not|no|nadie|personne|niemand|nessuno|ninguém|un|une|el|la|le|der|die|ein|eine)(?: |$)/iu.test(a))return null;
   return {code,who,raw,plotRole:head}
  }
  return finalRole(value)
 }
 // Match an already stated role and identity across translations. Use
 // only the parsed role, never a keyword found elsewhere in the cue.
 const roleGroups=[
  "killer murderer హంతకుడు హంతకురాలు కిల్లర్ hanthakudu hantakudu कातिल हत्यारा கொலையாளி ಕೊಲೆಗಾರ കൊലയാളി খুনি হত্যাকারী asesino asesina assassino assassina tueur tueuse mörder mörderin убийца القاتل القاتلة 凶手 兇手 犯人 殺人犯 범인 살인자",
  "traitor ద్రోహి गद्दार துரோகி ದ್ರೋಹಿ വഞ്ചകൻ traidor traidora traître verräter traditore предатель الخائن 叛徒 裏切り者 배신자",
  "thief దొంగ donga चोर திருடன் ಕಳ್ಳ കള്ളൻ চোর вор اللص"
 ].map(group=>new Set(clean(group).split(" ")));
 function factKey(d,text){
  if(!d.plotRole)return null;
  const role=clean(d.plotRole).replace(/^(?:凶手|兇手)(?:就是|是)$/u,"凶手")
   .replace(/^(叛徒|內鬼|内鬼)(?:就是|是)$/u,"$1")
   .replace(/^(犯人|殺人犯|裏切り者)(?:は|です|だった|だ|でした)$/u,"$1")
   .replace(/^(범인|살인자|배신자)(?:은|는|이야|입니다|이에요|이다)$/u,"$1");
  const tokens=role.split(" ");
  const group=roleGroups.findIndex(names=>tokens.some(t=>names.has(t)));
  if(group<0)return null;
  const relatives=family.get(d.who);
  if(!relatives)return group+"|named|"+d.who;
  const owner=clean(text).split(" ").find(t=>["her","his","your","మీ","నీ","mee"].includes(t));
  return [group,owner||"speaker",relatives[0]].join("|")
 }
 // Restrict clues to an explicit plot question or a direct secret. Store a
 // boundary in the original string, never a normalized copy of the answer.
 const prompts=[
  ["en",/^(?:what (?:is|was|s)|tell me) (?:the |your )?(?:password|passphrase|code word|secret code|access code|safe combination|combination to the safe)$/u],
  ["te",/^(?:అసలు )?(?:పాస్ వర్డ్|పాస్వర్డ్|పాస్‌వర్డ్|రహస్య సంకేతం|రహస్య కోడ్|సీక్రెట్ కోడ్|password|secret code) (?:ఏంటి|ఏమిటి|ఏది|enti|emiti)$/u],
  ["hi",/^(?:पासवर्ड|गुप्त कोड|कोड शब्द) क्या (?:है|था)$/u],
  ["es",/^cuál (?:es|era) (?:la contraseña|el código secreto)$/u],
  ["fr",/^quel (?:est|était) le (?:mot de passe|code secret)$/u],
  ["de",/^wie (?:lautet|lautete|ist) das (?:passwort|codewort)$/u],
  ["zh",/^(?:密码|密碼|暗号|暗號)(?:是什么|是什麼)$/u],
  ["ja",/^(?:暗証番号|パスワード|合言葉)は$/u]
 ];
 const secretStart=/^(?:(?:the|our|your|my) )?(?:password|passphrase|code word|secret code|access code|safe combination) (?:is|was)\s+/iu;
 const numberWords=/^(?:(?:zero|one|two|three|four|five|six|seven|eight|nine)\s+){2,7}(?:zero|one|two|three|four|five|six|seven|eight|nine)$/iu;
 const nonanswer=/^(?:మర్చిపోయాను|మరిచిపోయాను|చెప్పను|మార్చాను|మర్చిపోయా|గుర్తు|भूल|बदल|गलत|याद|a|an|the|i|we|he|she|you|my|your|they|it|this|that|wrong|ask|try|please|sorry|access|denied|invalid|expired|incorrect|correct|required|unavailable|changed|missing|lost|forgotten|secret|again|nothing|unknown|remember|maybe|tell|wait|use|new|check|reset|password|case|too|still|only|je|aucun|keine?|ich|no|nunca|నాకు|మారింది|అడుగు|లేదు|పాస్|पता|नहीं)(?: |$)|不知道|不清楚|忘了|わかりません|知りません|忘れた/u;
 // Limit mixed replies to concrete physical landmarks. Telugu postpositions
 // follow the noun, so retain that noun for the earlier-disclosure veto.
 const enPlaceQ=/^where (?:is |was |did |have )/u;
 const enPlot=/\b(?:evidence|missing key|murder weapon|body|treasure|stolen|loot|ransom|secret entrance|hideout|hidden|buried)\b|\b(?:hide|bury)\b.*\b(?:weapon|key|gun|knife|money|jewels|gold|diamonds|corpse)\b/u;
 const tePlaceQ=/^(?:ఆ |the )?(?:సాక్ష్యం|సాక్ష్యాన్ని|ఆధారం|శవం|శవాన్ని|హత్యాయుధం|ఆయుధం|ఆయుధాన్ని|దాచిన నిధి|దొంగిలించిన సొమ్ము|తాళం చెవి|evidence|body|weapon|dachina nidhi|murder weapon|missing key|treasure) (?:ఎక్కడ(?:ు(?:ంది|న్నది)| (?:ఉంది|దాచావు|దాచారు|పాతిపెట్టారు))?|ekkada(?: undi| daach?aaru| dacharu| dachavu)?|ekkadundi)$/u;
 const teLandmark=/^(?:(?:పాత|old) )?(బావి|గుడి|వంతెన|బల్ల|మంచం|అద్దం|తలుపు|మెట్ల|చెట్టు|రాయి|సోఫా|బీరువా|పెట్టె|bridge|mirror|bed|table|temple|tree|door|gudi|baavi|vantena|addam|mancham|balla) (?:కింద|క్రింద|వెనుక|వెనకాల|దగ్గర|పక్కన|kinda|krinda|venaka|venakala|daggara|pakkana)(?: ఉంది| దాచాను| దాచారు| undi)?$/u;
 const teInside=/^(పెట్టె|లాకర్|బీరువా|గది|బావి)లో(?: ఉంది| దాచాను| దాచారు)?$/u;
 const landmarks=new Map();
 for(const group of [
  "బావి బావిలో well baavi", "గుడి గుడిలో temple gudi", "వంతెన bridge vantena",
  "బల్ల table balla", "మంచం bed mancham", "అద్దం mirror addam", "తలుపు door",
  "మెట్ల stairs steps", "చెట్టు tree", "రాయి rock stone", "సోఫా couch sofa",
  "బీరువా బీరువాలో cupboard wardrobe", "పెట్టె పెట్టెలో box", "లాకర్ లాకర్లో locker",
  "గది గదిలో room"
 ]){
  const names=group.split(" ");
  for(const noun of names)landmarks.set(noun,names)
 }
 function clue(text,question,within,earlier){
  const direct=text.match(secretStart);
  const code=direct?"en":prompts.find(([,pattern])=>pattern.test(question))?.[0];
  const answer=within?text.slice(text.search(ask)+1).trimStart():text.trimStart();
  const raw=answer.replace(/[.!。！।…]+$/u,"").trim();
  let phrase,reason,landmark;
  if(code){
   phrase=raw.replace(direct?secretStart:/^(?:it (?:is|was)|it['’]s)\s+/iu,"");
   const normalized=clean(phrase);
   if(!normalized||phrase.length>48||nonanswer.test(normalized)||uncertain.test(normalized)||teUncertain.test(normalized)||
      ordinary.test(normalized)||/[<>{}:=,]|https?|www\./iu.test(phrase))return null;
   const shortName=nameShape.test(phrase)&&!/\b(?:or|and|not|forgot|unknown|unsure|sorry)\b/iu.test(normalized);
   const local=/^[\p{Script=Telugu}\p{Script=Devanagari}\p{M}]{2,20}(?:\s+[\p{Script=Telugu}\p{Script=Devanagari}\p{M}]{2,20})?$/u.test(phrase);
   const joined=(code==="zh"||code==="ja")&&/^[\p{Script=Han}\p{Script=Katakana}]{2,8}$/u.test(phrase);
   if(!shortName&&!local&&!joined&&!/^\p{Nd}{3,10}$/u.test(phrase)&&!numberWords.test(phrase))return null;
   reason="secret_phrase"
  }else if((enPlaceQ.test(question)&&enPlot.test(question))||tePlaceQ.test(question)){
   const local=teLandmark.exec(clean(raw))||teInside.exec(clean(raw));
   if(local){
    phrase=raw;
    landmark=local[1];
   }else{
    phrase=raw.replace(/^(?:it (?:is|was)|it['’]s|(?:we|i|she|he|they) (?:hid|buried|left|put) (?:it|them))\s+/iu,"");
    if(!/^(?:behind|under|beneath|inside|above|below|in|by|beside|near|underneath|beyond) (?:the|a|an|my|his|her|our|your|their) [\p{L}'’-]+(?: [\p{L}'’-]+){0,2}$/iu.test(phrase)||
       /\b(?:opinion|case|review|circumstances|process|way|middle|morning|evening|meantime|time|future|past|if|probably|maybe|or|and|somewhere|first place|wrong hands|absence|end|of|interest|control|care|hands|eyes|mind|sense|context|hope|event)\b/u.test(clean(phrase)))return null;
   }
   reason="concealed_location"
  }else return null;
  const value=clean(phrase);
  if(!value||match(question,value)||earlier.some(h=>match(h,value)))return null;
  if(reason==="concealed_location"){
   const noun=landmark||value.split(" ").at(-1);
   const names=landmarks.get(noun)||[noun];
   if(names.some(n=>match(question,n)||earlier.some(h=>match(h,n))))return null
  }
  return {reason,from:text.lastIndexOf(phrase),language:code||(landmark||tePlaceQ.test(question)?"te":"en"),review_only:true}
 }
 // A short reply can supply just one missing argument. Match the subject,
 // verb and object pronoun before considering its remaining noun phrase.
 // No answer is inferred from an isolated noun, or sent to the timing engine.
 const past=new Map(Object.entries({
  see:"saw",meet:"met",spot:"spotted",find:"found",discover:"discovered",
  uncover:"uncovered",recover:"recovered",buy:"bought",purchase:"purchased",
  paint:"painted",draw:"drew",sketch:"sketched",illustrate:"illustrated"
 }));
 const verbsTE=new Map([["కొన్నాడు",["he","buy"]],["కొంది",["she","buy"]],
  ["కనుగొన్నాడు",["he","find"]],["కనుగొంది",["she","find"]]]);
 const nativeSubject=new Map([["అతను","he"],["ఆమె","she"]]);
 const objectNames=new Map();
 for(const line of [
  "diary డైరీ", "notebook నోటుబుక్ నోటుపుస్తకం", "passport పాస్పోర్ట్",
  "photograph photo ఫోటో", "ring ఉంగరం", "crown కిరీటం", "necklace నెక్లెస్",
  "mask ముసుగు", "letter ఉత్తరం", "key తాళంచెవి", "painting చిత్రం"
 ]){
  const names=line.split(" ");
  for(const n of names)objectNames.set(n,names)
 }
 const objectTypes={
  find:/^(?:the|a|an) (?:(?:old|original|secret|hidden|lost|missing|torn|damaged|sealed|second|burnt|stolen|forgotten|encrypted|bloodstained) )?(?:diary|journal|notebook|letter|envelope|document|passport|photograph|photo|map|recording|tape|painting|receipt|file|weapon|knife|pistol|revolver|key|locket|ring|necklace|mask|crown|ledger|manuscript|will|lockbox|fingerprint)$/u,
  buy:/^(?:(?:a|an|the) )?(?:gold|golden|silver|diamond|pearl|ivory|glass|crystal|emerald|sapphire|ruby|platinum|antique|jeweled|jewelled) (?:rings?|masks?|slippers|shoes|earrings|necklaces?|crowns?|pendants?|lockets?|bracelets?|mirrors?|daggers?|watches|watch|statues?|tiaras?|brooches|brooch)$/u,
  paint:/^(?:the|a|an) (?:(?:old|abandoned|ruined|hidden|stormy|burning|empty|deserted|red|blue|black|silver) )?(?:ocean|sea|river|lake|mountains?|forest|island|skyline|moon|sunset|sunrise|castle|palace|tower|lighthouse|portrait|victim|suspect|killer|murderer|crime scene|bridge|cathedral|village|temple|harbor|harbour)$/u
 };
 const placeAnswer=/^(?:in|inside|at|on|near|beside|under|behind|outside|beneath|beyond) (?:the|an|a) (?:(?:north|south|east|west|upper|lower|old|hidden|abandoned|deserted|secret|locked|empty|ruined|underground) )?(?:wing|tower|station|warehouse|mansion|house|cellar|basement|attic|tunnel|garage|dock|harbor|harbour|forest|temple|church|hospital|castle|palace|vault|office|bridge|garden|hotel|library|cabin|factory|cave|lighthouse|courtyard|gate|entrance|hallway|corridor)$/u;
 const animalAnswer=/^(?:a|an|the) (?:(?:pet|wild|stray|trained|black|white|little) )?(?:dog|cat|monkey|raccoon|raven|crow|parrot|owl|eagle|magpie|bird|fox|wolf|rat|mouse|squirrel|bear|goat|goose|puppy|kitten|otter|badger|ape|chimpanzee|horse|gull|seagull|ferret)$/u;
 function argumentAnswer(text,q,within,earlier){
  const raw=(within?text.slice(text.search(ask)+1):text).trim().replace(/[.!।]+$/u,"").trimEnd();
  const qEn=/^(what|where) did (he|she|you|they|we|i) ([a-z]+)(?: (it|them|him|her|us|me))?$/u.exec(q);
  const qTe=/^(అతను|ఆమె) (?:ఏం|ఏమి) (\S+)$/u.exec(q);
  let phrase,reason,language="en";
  if(qEn||qTe){
   const native=qTe&&verbsTE.get(qTe[2]);
   if(qTe&&(!native||nativeSubject.get(qTe[1])!==native[0]))return;
   const [,kind,subject,verb,object]=qEn||[null,"what",...native];
   if(!past.has(verb)||(kind==="where")!==!!object)return;
   if(qTe)language="te";
   const answer=/^(\S+)\s+(\S+)\s+(.+)$/u.exec(raw);
   if(!answer)return;
   const tail=/^(అతను|ఆమె)\s+(.+?)\s+(\S+)$/u.exec(raw);
   const actor=tail?nativeSubject.get(tail[1]):clean(answer[1]);
   if(subject==="you"?!["i","we"].includes(actor):actor!==subject)return;
   if(tail){
    const form=verbsTE.get(tail[3]);
    if(!form||form[0]!==actor||form[1]!==verb||object)return;
    language="te";phrase=tail[2]
   }else{
    if(clean(answer[2])!==past.get(verb))return;
    phrase=answer[3]
   }
   if(object){
    const ref=/^(it|them|him|her|us|me)\s+(.+)$/iu.exec(phrase);
    if(!ref||clean(ref[1])!==object||!["see","find","meet","spot"].includes(verb))return;
    phrase=ref[2];
    if(!placeAnswer.test(clean(phrase)))return;
    reason="location_answer"
   }else{
    const type=["find","discover","uncover","recover"].includes(verb)?"find":
     ["buy","purchase"].includes(verb)?"buy":
     ["paint","sketch","draw","illustrate"].includes(verb)?"paint":null;
    if(!type)return;
    const value=clean(phrase);
    const te=tail&&(type==="find"?/^(?:(?:పాత|రహస్య|చిరిగిన) )?(?:డైరీ|నోటుబుక్|నోటుపుస్తకం|పాస్పోర్ట్|ఫోటో|ఉత్తరం|ఉంగరం|తాళంచెవి)$/u:
     /^(?:వెండి|బంగారు|వజ్రాల|ముత్యాల) (?:కిరీటం|ఉంగరం|నెక్లెస్|ముసుగు)$/u).test(value);
    if(!objectTypes[type].test(value)&&!te)return qTe?false:undefined;
    reason="object_answer"
   }
  }else if(/^who (?:took|stole|robbed|broke|opened|attacked|raided|snatched|grabbed|ate)\b/u.test(q)){
   const reply=/^the (?:culprit|thief|robber|intruder|burglar|attacker|suspect) (?:was|is)\s+(.+)$/iu.exec(raw);
   if(!reply||!animalAnswer.test(clean(reply[1])))return;
   phrase=reply[1];reason="unexpected_agent"
  }else return;
  if(!/^[\p{L}\p{M}\u200c\u200d\s]+$/u.test(raw))return false;
  const noun=clean(phrase).split(" ").at(-1);
  const aliases=objectNames.get(noun)||landmarks.get(noun)||[noun];
  if(aliases.some(n=>match(q,n)||earlier.some(h=>match(h,n))))return false;
  const from=text.lastIndexOf(phrase);
  return {reason,from,to:raw.endsWith(phrase)?text.length:from+phrase.length,language,review_only:true}
 }
 function customRule(custom){
  if(!custom)return null;
  const fields=["question","answer","exclude"].map(key=>words(String(custom[key]||"").slice(0,320)).slice(0,16));
  if(!fields[0].length||!fields[1].length)return null;
  return {code:"custom",q:fields[0],a:fields[1],n:fields[2],joined:fields[0].some(x=>joinedText.test(x))};
 }
 // Return only cue numbers, language codes and review reasons. No time is inferred.
 // A first-person reply needs a specific plot question. Generic "who",
 // occupation, location and status prompts cannot trigger this rule.
 const admissions=[
  ["en",/^who (?:is|was) the (?:real )?(?:killer|murderer|traitor|culprit|thief|impostor|mastermind)$/u,/^(?:it was me|it s me|it is me|i am|i was|me)$/u],
  ["en",/^who (?:killed|murdered|poisoned|betrayed) (?:him|her|them|us|you)$/u,/^(?:i did|it was me|me)$/u],
  ["te",/^(?:అసలు |నిజమైన )?(?:హంతకుడు|హంతకురాలు|కిల్లర్|ద్రోహి|దొంగ|నిందితుడు|killer|traitor|hantakudu|hanthakudu|donga) (?:ఎవరు|ఎవడు|evaru|yevaru)$/u,/^(?:నేనే|nene|nené|neney|nēnē)$/u],
  ["te",/^(?:అతన్ని|అతనిని|ఆమెను|వాడిని|వాళ్లను) (?:చంపింది ఎవరు|ఎవరు చంపారు|ఎవరు చంపాడు)$/u,/^(?:నేనే|నేనే చంపాను|నేను చంపాను|nene|nēnē)$/u],
  ["hi",/^(?:असली )?(?:कातिल|हत्यारा|चोर|गद्दार) कौन (?:है|था)$/u,/^(?:मैं|मैं ही|मैं हूँ|मैं हूं|मैं था|मैं थी)$/u],
  ["ta",/^(?:கொலையாளி|திருடன்|துரோகி) யார்$/u,/^(?:நான்தான்|நான் தான்|நானே)$/u],
  ["kn",/^(?:ಕೊಲೆಗಾರ|ಕಳ್ಳ|ದ್ರೋಹಿ) ಯಾರು$/u,/^(?:ನಾನೇ|ನಾನು)$/u],
  ["ml",/^(?:കൊലയാളി|കള്ളൻ|വഞ്ചകൻ) (?:ആര്|ആരാണ്)$/u,/^(?:ഞാനാണ്|ഞാൻ തന്നെ)$/u],
  ["bn",/^(?:খুনি|হত্যাকারী|চোর) কে$/u,/^(?:আমি|আমিই)$/u],
  ["es",/^quién (?:es|era|fue) (?:el|la) (?:asesin[oa]|culpable|traidor[a]?)$/u,/^(?:soy yo|fui yo|yo)$/u],
  ["fr",/^qui (?:est|était) (?:le|la) (?:tueur|tueuse|meurtrier|meurtrière|coupable|traître)$/u,/^(?:c est moi|c était moi|moi)$/u],
  ["pt",/^quem (?:é|era|foi) (?:o|a) (?:assassin[oa]|culpad[oa]|traidor)$/u,/^(?:sou eu|fui eu|eu)$/u],
  ["it",/^chi (?:è|era) (?:il colpevole|la colpevole|l assassin[oa]|il traditore)$/u,/^(?:sono io|ero io|io)$/u],
  ["de",/^wer (?:ist|war) (?:der mörder|die mörderin|der täter|die täterin|der verräter)$/u,/^(?:ich bin es|ich war es|ich)$/u],
  ["ru",/^кто (?:убийца|предатель|вор)$/u,/^(?:это я|я)$/u],
  ["ar",/^من (?:هو |هي )?(?:القاتل|القاتلة|اللص|الخائن)$/u,/^(?:أنا|انا)$/u],
  ["zh",/^(?:(?:凶手|兇手|叛徒|内鬼|內鬼)是[谁誰]|[谁誰]是(?:凶手|兇手|叛徒|内鬼|內鬼))$/u,/^(?:是我|就是我|我)$/u],
  ["ja",/^(?:犯人|殺人犯|裏切り者)は誰(?:ですか|だ)?$/u,/^(?:私です|僕です|俺だ|私だ|僕だ)$/u],
  ["ko",/^(?:범인|살인자|배신자)(?:은|는) 누구(?:야|예요|입니까)$/u,/^(?:나야|저예요|접니다|나다)$/u]
 ];
 function admission(prompt,reply){
  if(prompt.length>100||reply.length>48||
     !/^¿?[\p{L}\p{M}\p{Zs}'’\u200c\u200d]+$/u.test(prompt)||
     !/^[\p{L}\p{M}\p{Zs}'’\u200c\u200d]+[.!。！।]?$/u.test(reply))return;
  const q=clean(prompt),a=clean(reply);
  for(const [code,question,answer] of admissions){
   if(!question.test(q))continue;
   let other=null;
   if(!answer.test(a)){
    if(code==="en"&&/^(?:నేనే|nene|neney|nēnē)$/u.test(a))other="te";
    else if(code==="te"&&/^(?:it was me|it s me|me)$/u.test(a))other="en";
    else return
   }
   return {key:q,question:code,answer:other||code}
  }
 }
 // ASR and automatic transcripts often drop the question mark between
 // a Telugu identity question and a short answer. Restrict inference to
 // explicit roles and complete family answers, never an arbitrary name.
 const tePrompt=/^(?:(?:అసలు|asalu|the|real) )?(?:కిల్లర్|కిల్లరు|కిలర్|కిలరు|హంతకుడు|హంతకురాలు|దొంగ|నేరస్తుడు|కల్ప్రిట్|మర్డరర్|సాక్షి|killer|hantakudu|hanthakudu|donga|thief|culprit|murderer|witness) ?(?:ఎవరు|ఎవడు|ఎవరీ|yevaru|evaru|evaroo|evadu)$/u;
 const enSpokenPrompt=/^who (?:is|was) (?:the )?(?:real )?(?:killer|murderer|traitor|thief|culprit|witness)$/u;
 const teReply=/^(?:(?:మా|నా|మై|naa|na|maa|ma|my) )?(?:నాన్నే?|అమ్మే?|అన్నయ్యే?|తమ్ముడే?|అక్కే?|చెల్లెలే?|తండ్రి|నాన్నగారే|ఫాదర్|బ్రదర్|సిస్టర్|మదర్|డాడ్|nanna|naanna|amma|annayya|tammudu|thammudu|akka|chelli|father|mother|brother|sister|dad|mom)$/u;
 function teSpokenPair(line,previous,lang){
  const tokens=line.split(" ");
  const context=lang==="te"||/[\u0c00-\u0c7f]|(?:^| )(?:evaru|yevaru|evadu|evaroo)(?: |$)/u.test(previous+" "+line);
  if(!context)return false;
  const prompt=s=>tePrompt.test(s)||enSpokenPrompt.test(s);
  const reply=s=>teReply.test(s.replace(/^(?:it (?:is|was)|అది|అతను|ఆమె) /u,""));
  if(prompt(previous)&&reply(line))return true;
  return [1,2,3,4,5].some(i=>prompt(tokens.slice(0,i).join(" "))&&reply(tokens.slice(i).join(" ")))
 }
 function detect(cues,terms="",language="",custom=null){
  const wanted=[...new Set(terms.slice(0,1600).split(/\r?\n/).map(clean).filter(x=>x.length>1||/\p{L}/u.test(x)))].slice(0,32);
  const found=[],history=[],seen=new Set();
  // Only the worker owns these normalized strings. Never include them in flags.
  const spoken=new Set(),admitted=new Set(),facts=new Set();
  const lang=language.toLowerCase().split("-")[0],selected=packs.find(p=>p.code===lang);
  const user=customRule(custom);
  const rules=[user,selected,...packs.filter(p=>p!==selected)].filter(Boolean);
  let lastEnd=0,previousOverlap=false;
  for(let i=0;i<cues.length;i++){
   const c=cues[i],prev=cues[i-1],line=clean(c.text);
   const earlier=history.slice(-32);
   const repeated=spoken.has(line);
   if(c.text.length<=480)spoken.add(line);
   let fresh;
   for(const term of wanted)if(!seen.has(term)&&match(line,term)){fresh??=term;seen.add(term)}
   const overlap=lastEnd>c.start||cues[i+1]?.start<c.end;
   const prevUnsafe=previousOverlap;
   previousOverlap=overlap;
   lastEnd=Math.max(lastEnd,c.end);history.push(line);if(history.length>32)history.shift();
   if(overlap||!permitted(c)||!line)continue;
   const text=visibleQ(c.text);
   const parts=text.split(ask);
   if(parts.length>2||endQ.test(text))continue;
   const within=parts.length===2;
   const a=within?clean(parts[1]):line;
   if(!a||uncertain.test(a)||teUncertain.test(a))continue;
   if(!repeated&&teSpokenPair(a,within?clean(parts[0]):
       permitted(prev)&&!prevUnsafe&&c.start-prev.end<=5000000?clean(prev.text):"",lang)){
    found.push({cue:c.id,reason:"identity_answer",question:"te",answer:"te",review_only:true});continue
   }
   if(fresh&&match(a,fresh)&&(!within||!match(clean(parts[0]),fresh))){
    found.push({cue:c.id,reason:"first_occurrence",review_only:true});continue
   }
   const paired=within||permitted(prev)&&!prevUnsafe&&endQ.test(visibleQ(prev.text))&&c.start-prev.end<=5000000;
   if(paired){
    const prompt=within?parts[0]:visibleQ(prev.text).trim().slice(0,-1);
    const confession=admission(prompt.trim(),parts.at(-1).trim());
    if(confession){
     const {key,question,answer}=confession;
     if(!admitted.has(key))found.push({cue:c.id,reason:within?"question_and_answer":"identity_answer",question,answer,review_only:true});
     admitted.add(key);
     continue
    }
   }
   if(text===c.text&&(paired||secretStart.test(text))){
    const question=paired?clean(within?parts[0]:prev.text):"";
    const argument=paired?argumentAnswer(text,question,within,earlier):undefined;
    if(argument===false)continue;
    const detail=argument||clue(text,question,within,earlier);
    if(detail){found.push({cue:c.id,...detail});continue}
   }
   if(!within){
    const d=disclosure(text);
    if(d){
     const fact=factKey(d,text);
     if(fact&&facts.has(fact))continue;
     if(fact)facts.add(fact);
     const end=d.who.split(" ").at(-1);
     const aliases=family.get(end)||d.who.split(" ");
     if(!repeated&&!earlier.some(h=>match(h,d.who)||aliases.some(t=>mentioned(h,t))))
      found.push({cue:c.id,reason:"identity_disclosure",answer:d.code,question:d.code,review_only:true})
     continue
    }
    if(!paired)continue
   }
   const rawQ=within?parts[0]:prev.text, q=clean(rawQ);
   const raw=parts.at(-1).trim().replace(/[”’»"』」]+$/gu,"");
   const sentence=raw.replace(/\b(Dr|Mr|Mrs|Ms|Prof)\.(?=\s+\p{Lu})/gu,"$1");
   if(!q||a.length>84||a.split(" ").length>8||/[.!。！।…]\s*\p{L}/u.test(sentence))continue;
   const disclosed=t=>match(q,t)||earlier.some(h=>match(h,t));
   const qa=q.split(" "),aa=a.split(" ");
   let first=0,last=0;
   while(qa[first]&&qa[first]===aa[first])first++;
   while(last<Math.min(qa.length,aa.length)-first&&qa.at(-1-last)===aa.at(-1-last))last++;
   const focus=aa.slice(first,aa.length-last).join(" ");
   const frame=first&&last&&qa.length-first-last===1&&aa.length-first-last<=3&&focus.length>1&&qa[0].length>=3&&!disclosed(focus);
   const qs=rules.filter(p=>p.q.some(t=>(p===selected||p===user||!ambiguous.has(t)||q===t)&&has(q,t,p.joined)));
   let pair=qs.find(p=>prefixFor(p,a));
   if(!pair&&first&&first<=4&&qs.some(p=>p.code==="te")){
    const te=qs.find(p=>p.code==="te");
    const suffix=aa.slice(first).join(" ");
    const possessive=prefixFor(te,suffix);
    if(possessive)pair={...te,a:[aa.slice(0,first).join(" ")+" "+possessive]};
   }
   if(!pair&&frame&&(!selected||!qs.length||lang==="am")){
    found.push({cue:c.id,reason:"repeated_question_frame",review_only:true});continue
   }
   if(!qs.length)continue;
   if(!pair){
    // Prefer an answer in the question language. Cross-language guesses require
    // explicit mixed mode or a Telugu/English pairing with a known opening.
    pair=rules.find(p=>p!==user&&prefixFor(p,a)&&
      ((lang==="mixed"&&prefixFor(p,a).length>=2)||
       (["en","te"].includes(p.code)&&qs.some(x=>["en","te"].includes(x.code)))));
   }
   if(!pair||pair.n.some(n=>has(a,n,pair.joined)))continue;
   let prefix=prefixFor(pair,a);
   let answer=a.slice(prefix.length).trim();
   // Compare the identity itself, excluding trailing copulas shared with the question.
   if(pair.code==="hi")answer=answer.replace(/ (?:है|हैं|थे|थी|था)$/u,"");
   if(pair.code==="bo")answer=answer.replace(/ རེད$/u,"");
   if(pair.code==="en"){
    answer=answer.replace(/^(my|our|the|a|an|your|her|his|their) /,"");
    const head=answer.split(" ").at(-1);
    const mixedKin=(lang==="mixed"||qs.some(x=>x.code==="te"))&&family.has(head);
    if(statusWord.test(answer)||/^(?:dr|mr|mrs|ms|prof|professor|sir|miss)$/u.test(answer))continue;
    if(prefix.startsWith("the ")&&role.test(head)&&answer.includes(" ")&&!/^(?:step|elder|younger|older|twin) /u.test(answer))continue;
    const named=/\s\p{Lu}[\p{L}\p{M}'’-]{1,40}[.!]?$/u.test(raw);
    const te=/^(?:నా|మా|మన|నీ|మీ) [\p{Script=Telugu}\p{M}]+$/u.test(answer);
    if(!role.test(head)&&!named&&!te&&!mixedKin||ordinary.test(a)||/\b(?:new|north|south|east|west|san|santa|los|mount|lake|fort|port) \p{L}/u.test(answer))continue;
    if(!te&&!role.test(head)&&answer.split(" ").length>1){
     const names=sentence.replace(/[.!]$/u,"").split(/\s+/u).slice(-answer.split(" ").length);
     if(!names.every(w=>/^\p{Lu}/u.test(w)||role.test(clean(w))))continue
    }
   }
   const emphaticName=pair.code==="te"&&["అతనే","ఆమెనే","తనే"].includes(prefix)&&/^[\p{Script=Telugu}\p{M}]{2,30}$/u.test(answer);
   if(!emphaticName&&!personEvidence(pair.code,answer,sentence))continue;
   if(!answer||answer.split(" ").length>4||disclosed(answer))continue;
   const finalWord=answer.split(" ").at(-1);
   if(finalWord.length>=2&&disclosed(finalWord))continue;
   if((lang==="mixed"||pair.code==="te")&&family.get(finalWord)?.some(t=>(lang==="mixed"||/\p{Script=Telugu}/u.test(t))&&disclosed(t)))continue;
   const question=qs.includes(pair)?pair:qs[0];
   found.push({cue:c.id,reason:within?"question_and_answer":"identity_answer",question:question.code,answer:pair.code,review_only:true})
  }
  return found
 }
 // Locate a conservative outer phrase in the selected original cue. Never use
 // normalized offsets to slice a raw string. Cluster ends include attached marks.
 function excerpt(text,flag,terms=""){
  if(!flag||!text||text.length>480||!Intl.Segmenter)return null;
  const parts=Array.from(new Intl.Segmenter(undefined,{granularity:"grapheme"}).segment(text),e=>e.segment);
  const span=(lo,hi)=>{
   while(lo<hi&&!parts[lo].trim())lo++;
   while(hi>lo&&!parts[hi-1].trim())hi--;
   if(lo>=hi)return null;
   return [parts.slice(0,lo).join(""),parts.slice(lo,hi).join(""),parts.slice(hi).join("")];
  };
  const pivot=parts.findIndex(s=>ask.test(s));
  if(["location_answer","object_answer","unexpected_agent"].includes(flag.reason)){
   let pos=0,lo=-1;
   for(let i=0;i<parts.length;i++){
    if(pos===flag.from)lo=i;
    pos+=parts[i].length;
    if(pos===flag.to&&lo>=0)return span(lo,i+1)
   }
   return null
  }
  if(["secret_phrase","concealed_location","hidden_evidence","riddle_answer","revealed_motive"].includes(flag.reason)){
   let pos=0;
   for(let i=0;i<parts.length;i++){
    if(pos===flag.from)return span(i,parts.length);
    pos+=parts[i].length
   }
   return null
  }
  if(flag.reason==="first_occurrence"){
   const wanted=terms.slice(0,1600).split(/\r?\n/).map(clean).filter(x=>x.length>1||/\p{L}/u.test(x)).slice(0,32);
   const line=clean(text);
   let earliest=null;
   for(const term of wanted){
    const pos=joinedText.test(term)?line.indexOf(term):(" "+line+" ").indexOf(" "+term+" ");
    if(pos<0)continue;
    if(earliest&&term!==earliest.term)return null;
    earliest={pos,term};
   }
   if(!earliest)return null;
   let lo=-1,hi=-1;
   for(let i=0;i<parts.length;i++){
    const len=clean(parts.slice(0,i+1).join("")).length;
    if(lo<0&&len>earliest.pos)lo=i;
    if(len>=earliest.pos+earliest.term.length){hi=i+1;break}
   }
   return lo>=0&&hi>lo&&clean(parts.slice(lo,hi).join(""))===earliest.term?span(lo,hi):null
  }
  if(flag.reason==="question_and_answer")return pivot<0?null:span(pivot+1,parts.length);
  if(flag.reason==="identity_answer")return span(0,parts.length);
  if(flag.reason==="identity_disclosure"){
   const raw=disclosure(visibleQ(text))?.raw;
   if(!raw)return null;
   const at=text.lastIndexOf(raw);
   if(at<0)return null;
   const lo=parts.findIndex((_,i)=>parts.slice(0,i).join("").length===at);
   if(lo>=0)return span(lo,parts.length)
  }
  return null
 }
 // Require an explicit plot or riddle setup before considering open-ended
 // English objects or motives. Both Rust context depths must agree. The
 // language rules retain priority for identities and protected scripts.
 function contextKind(text){
  if(!text||text.length>480||!/\?\s*$/u.test(text))return "";
  if(/^what\b.*\b(?:punchline|riddle)\b/iu.test(text))return "riddle_answer";
  if(/^what (?:did|do|does)\b.*\b(?:find|discover|recover|steal|take|hide|uncover|see)\b.*\b(?:vault|crime scene|safe|basement|hidden|murder|secret|locker|coffin|grave|victim|suspect|footage|evidence)\b/iu.test(text))return "hidden_evidence";
  if(/^why\b.*\b(?:betray|kill|murder|steal|fake|frame|poison|kidnap|betrayed|killed|murdered|stole|forged)\b/iu.test(text))return "revealed_motive";
  return ""
 }
 const needsContext=([cues,,language])=>/^(?:en|mixed)(?:-|$)/iu.test(language)&&cues.some(c=>!c.protected&&contextKind(c.text));
 function combine(cues,flags,pairs,long){
  const seen=new Set(flags.map(f=>f.cue)),extra=[];
  for(let i=1;i<cues.length;i++){
   const c=cues[i],q=cues[i-1],reason=contextKind(q.text);
   if(!reason||seen.has(c.id)||!permitted(q)||!permitted(c)||c.protected||q.protected||
      c.start-q.end>5000000||q.end>c.start||cues[i+1]?.start<c.end||endQ.test(c.text))continue;
   const short=pairs[i],wide=long[i],word=wide?.review?.word;
   if(!Number.isInteger(word)||word<1||word!==short?.review?.word||wide.cue!==c.id||short.cue!==c.id||
      wide.review.multiple||wide.review.sarcasm||wide.review.identity)continue;
   const from=[...c.text.matchAll(/\S+/gu)][word]?.index;
   if(from==null)continue;
   const value=clean(c.text.slice(from));
   if(!value||uncertain.test(value)||/\b(?:someone|somebody|something|anything|everything|nothing|somewhere|unsure|idea|unknown|forgot|remember|secret|obvious|usual|sorry|joking|joke|guess|later|could|might|probably|possibly)\b/u.test(value))continue;
   if(reason==="revealed_motive"&&(!value.startsWith("because ")||value.split(" ").length<4))continue;
   if(cues.slice(Math.max(0,i-32),i).some(h=>match(clean(h.text),value)))continue;
   extra.push({cue:c.id,reason,from,language:"en",review_only:true,context:wide.review.context})
  }
  return [...flags,...extra].sort((a,b)=>a.cue-b.cue)
 }
 // Use independent, cancellable worker instances. A scan neither competes
 // for editor request IDs nor changes approved timing or the media clock.
 function scan(args,source,onResult,onError){
  const pool=new Set();
  let stopped=false;
  const timer=setTimeout(fail,15000);
  function cancel(){
   stopped=true;clearTimeout(timer);
   for(const worker of pool)worker.terminate();
   pool.clear()
  }
  function fail(){if(!stopped){cancel();onError()}}
  function spawn(file,code){
   const url=code?URL.createObjectURL(new Blob([code],{type:"text/javascript"})):file;
   try{
    const w=new Worker(url);
    pool.add(w);w.onerror=w.onmessageerror=fail;
    return w
   }finally{if(code)URL.revokeObjectURL(url)}
  }
  function run(){
   let flags,short,long;
   const context=needsContext(args);
   const finish=()=>{
    if(stopped||!flags||context&&(!short||!long))return;
    let final;
    try{final=context?combine(args[0],flags,short,long):flags}catch{fail();return}
    cancel();onResult(final)
   };
   const rules=spawn("languages.js",typeof dialogueWorkerCode==="string"?dialogueWorkerCode:null);
   rules.onmessage=({data})=>{if(!Array.isArray(data)){fail();return}flags=data;finish()};
   rules.postMessage(args);
   if(!context)return;
   const core=spawn("engine.js",typeof workerCode==="string"?workerCode:null);
   const check=id=>core.postMessage({id,request:{source,context:id,export:false}});
   core.onmessage=({data})=>{
    if(stopped)return;
    const result=data?.result;
    if(!result?.review_only||result.findings?.length!==args[0].length){fail();return}
    if(data.id===2&&!short){short=result.findings;check(8)}
    else if(data.id===8&&short){long=result.findings;finish()}
    else fail()
   };
   check(2)
  }
  queueMicrotask(()=>{if(!stopped)try{run()}catch{fail()}});
  return {cancel}
 }
 return {detect,excerpt,scan,needsContext,codes:rows.map(r=>r[0])}
})();

if(typeof WorkerGlobalScope!=="undefined"&&self instanceof WorkerGlobalScope){
 self.onmessage=({data})=>self.postMessage(dialogueReview.detect(...data));
}
