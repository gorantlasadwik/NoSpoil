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
 ["en","who|whose|whom|which of them|which team member|which suspect|which one of them","my|our|it was|it is|that was|the culprit was|the killer was|the thief was|the winner was|the witness was|the caller was|the sender was|the spy was|the murderer was|your father is|your mother is|your brother is|your sister is","not|never|maybe|no|nobody|nothing|someone|perhaps|called|went|said|think|probably|don t|wasn t"],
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
  "sister sisters అక్క చెల్లెలు చెల్లి సోదరి akka chelli बहन behen hermana irmã sœur soeur sorella schwester сестра 姉 妹 姐姐 妹妹",
  "brother brothers అన్న అన్నయ్య తమ్ముడు సోదరుడు annayya thammudu tammudu भाई bhai hermano irmão frère fratello bruder брат 兄 弟 哥哥 弟弟",
  "mother mom mum అమ్మ తల్లి amma माँ मां madre mãe mère mutter мама 母 妈妈",
  "father dad నాన్న తండ్రి nanna naanna पिता padre pai père vater папа 父 爸爸"
 ].map(s=>s.split(" "));
 const family=new Map(kin.flatMap(group=>group.map(s=>[s,group])));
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
 function customRule(custom){
  if(!custom)return null;
  const fields=["question","answer","exclude"].map(key=>words(String(custom[key]||"").slice(0,320)).slice(0,16));
  if(!fields[0].length||!fields[1].length)return null;
  return {code:"custom",q:fields[0],a:fields[1],n:fields[2],joined:fields[0].some(x=>joinedText.test(x))};
 }
 // Return only cue numbers, language codes and review reasons. No time is inferred.
 function detect(cues,terms="",language="",custom=null){
  const wanted=[...new Set(terms.slice(0,1600).split(/\r?\n/).map(clean).filter(x=>x.length>1||/\p{L}/u.test(x)))].slice(0,32);
  const found=[],history=[],seen=new Set();
  const lang=language.toLowerCase().split("-")[0],selected=packs.find(p=>p.code===lang);
  const user=customRule(custom);
  const rules=[user,selected,...packs.filter(p=>p!==selected)].filter(Boolean);
  let lastEnd=0,previousOverlap=false;
  for(let i=0;i<cues.length;i++){
   const c=cues[i],prev=cues[i-1],line=clean(c.text);
   const earlier=history.slice(-32);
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
   if(fresh&&match(a,fresh)&&(!within||!match(clean(parts[0]),fresh))){
    found.push({cue:c.id,reason:"first_occurrence",review_only:true});continue
   }
   if(!within&&(!permitted(prev)||prevUnsafe||!endQ.test(visibleQ(prev.text))||c.start-prev.end>5000000))continue;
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
    if(/^(?:dr|mr|mrs|ms|prof|professor|sir|miss)$/u.test(answer))continue;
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
  return null
 }
 return {detect,excerpt,codes:rows.map(r=>r[0])}
})();

if(typeof WorkerGlobalScope!=="undefined"&&self instanceof WorkerGlobalScope){
 self.onmessage=({data})=>self.postMessage(dialogueReview.detect(...data));
}
