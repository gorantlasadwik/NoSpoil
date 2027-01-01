import fs from "node:fs";
import vm from "node:vm";
import assert from "node:assert/strict";
const sandbox={document:{getElementById:()=>null},Intl};
const api=vm.runInNewContext(fs.readFileSync("web/languages.js","utf8")+"\ndialogueReview",sandbox);
const samples=[
 ["te","ఆ సాక్షి ఎవరు?","నా అక్క."],
 ["te","Caller evaro telusaa?","Mana principal."],
 ["te","Who was it?","నా సోదరి."],
 ["te","ఎవరు వచ్చారు?","It was my sister."],
 ["hi","गवाह कौन था?","मेरी बहन।"],
 ["kn","ಸಾಕ್ಷಿ ಯಾರು?","ನನ್ನ ಅಕ್ಕ."],
 ["ta","அது யார்?","என் தங்கை."],
 ["ml","ആരാണ് സാക്ഷി?","എന്റെ സഹോദരി."],
 ["bn","সাক্ষী কে?","আমার বোন।"],
 ["ur","گواہ کون تھا؟","میری بہن۔"],
 ["ar","من كان الشاهد؟","كانت أختي."],
 ["es","¿Quién era?","Era mi hermana."],
 ["fr","Qui était là ?","C’était Marie."],
 ["de","Wer war dort?","Es war Anna."],
 ["it","Chi era?","Era Sara."],
 ["pt","Quem foi?","Foi Maria."],
 ["ru","Кто это был?","Это был Алексей."],
 ["tr","Kim geldi?","Benim ablam."],
 ["zh","那个人是谁？","是我姐姐。"],
 ["ja","犯人は誰？","私の姉。"],
 ["ko","누가 왔어?","내 동생."],
 ["th","เขาเป็นใคร?","คือพี่สาว"],
 ["vi","Đó là ai?","Là Lan."],
 ["id","Siapa dia?","Dia kakakku."],
 ["sw","Alikuwa nani?","Ni dada yangu."],
 ["en","Who did it?","It was the courier."]
];
const cues=lines=>lines.map((text,i)=>({text,id:i+1,start:i*2000000,end:i*2000000+1500000}));
for(const [code,q,a] of samples){
 const test=(lines,expect)=>assert.equal(api.detect(cues(lines),"",code).length,expect,code+" "+lines);
 test([q,a],1);
 test([q+" "+a],1);
 test([a,"...",q,a],0);
 test([q,a+"?"],0);
 const input=cues([q,a]);input[1].protected="access_or_multiline";
 assert.equal(api.detect(input,"",code).length,0);
 input[1].protected=null;input[0].end=3000000;
 assert.equal(api.detect(input,"",code).length,0)
}
for(const [q,a] of [["Who?","It wasn't my father."],["Who?","It was not her."],["ఎవరు?","నా అక్క కాదు."],["कौन?","मेरी बहन नहीं।"],["谁？","不是我的朋友"],["¿Quién?","No fue él."],["誰？","私の姉ではない。"],["Wer?","Es war nicht mein Vater."],["Who?","My sister called."],["When?","It was Tuesday."],["Sure?","My brother."]])
 assert.equal(api.detect(cues([q,a])).length,0,a);
for(const [term,line] of [["కిరణ్","అతను కిరణ్."],["Μαρία","Η Μαρία."],["凶手","他就是凶手。"],["አበበ","ስሙ አበበ"],["Åsa","A\u030Asa."]]){
 const answer=api.detect(cues(["... ",line,line]),term);
 assert.equal(answer.length,1);assert.equal(answer[0].cue,2)
}
assert.equal(api.detect(cues(["Cassandra."]),"Cass").length,0);
console.log("PASS",api.codes.length,"rule sets,",samples.length,"turn pairs in six contexts, 11 negative controls, 6 term checks")

const more=[
 ["mr","तेथे कोण होते?","माझी बहीण."],["gu","ત્યાં કોણ હતું?","મારી બહેન."],
 ["pa","ਉਹ ਕੌਣ ਸੀ?","ਮੇਰੀ ਭੈਣ।"],["or","ସେ କିଏ?","ମୋ ଭଉଣୀ।"],
 ["as","তেওঁ কোন?","মোৰ ভনী।"],["ne","त्यो को थियो?","मेरी बहिनी।"],
 ["si","ඒ කවුද?","මගේ නංගි."],["nl","Wie was dat?","Mijn zus."],
 ["sv","Vem var det?","Min syster."],["da","Hvem var det?","Min søster."],
 ["no","Hvem var der?","Min søster."],["fi","Kuka siellä oli?","Se oli Anna."],
 ["is","Hver var þar?","Það var Anna."],["pl","Kto to był?","Moja siostra."],
 ["cs","Kdo tam byl?","Moje sestra."],["sk","Kto tam bol?","Moja sestra."],
 ["ro","Cine era?","Era Ana."],["hu","Ki volt az?","Az én húgom."],
 ["el","Ποιος ήταν?","Ήταν η Άννα."],["uk","Хто там був?","Моя сестра."],
 ["bg","Кой беше там?","Моята сестра."],["sr","Ко је то?","Моја сестра."],
 ["hr","Tko je tamo?","Moja sestra."],["az","Orada kim var?","Mənim bacım."],
 ["fa","چه کسی آمد؟","خواهر من."],["he","מי היה שם?","זאת אחותי."],
 ["ms","Siapa itu?","Itu kakak saya."],["fil","Sino iyon?","Si Ana."],
 ["af","Wie was dit?","Dit was Anna."],["ca","Qui era?","La meva germana."],
 ["eu","Nor zen?","Nire arreba."],["et","Kes seal oli?","Minu õde."],
 ["lt","Kas ten buvo?","Mano sesuo."],["lv","Kas tur bija?","Mana māsa."],
 ["hy","Ով էր այնտեղ?","Իմ քույրը."],["ka","ვინ იყო იქ?","ჩემი და."],
 ["km","អ្នកណា?","គឺសុខា។"],["lo","ແມ່ນໃຜ?","ແມ່ນນາງ."],
 ["am","ማን ነው?","የእኔ ወንድም።"],
 ["be","Хто там быў?","Мая сястра."],
 ["bs","Ko je došao?","Moja sestra."],
 ["sl","Kdo je to?","Moja sestra."],
 ["mk","Кој дојде?","Мојата сестра."],
 ["kk","Бұл кім?","Менің әпкем."],
 ["ky","Бул ким?","Менин эжем."],
 ["ku","Ew kî ye?","Ew birayê min e."],
 ["mn","Хэн ирсэн бэ?","Миний эгч."],
 ["my","ဘယ်သူလဲ?","ကျွန်မရဲ့ အစ်မပါ။"],
 ["sq","Kush ishte?","Ishte Ana."],
 ["tg","Ин кист?","Ин хоҳари ман."],
 ["tk","Ol kim?","Meniň agam."],
 ["tt","Бу кем?","Минем апам."],
 ["ba","Был кем?","Минең апайым."],
 ["uz","Bu kim?","Mening opam."],
 ["yue","嗰個係邊個？","係我家姐。"],
 ["ga","Cé a bhí ann?","Mo dheirfiúr."],
 ["cy","Pwy oedd yno?","Fy chwaer."],
 ["eo","Kiu estis tie?","Mia fratino."],
 ["gl","Quen foi?","Foi Ana."],
 ["mt","Min kien hemm?","Kienet Marija."],
 ["lb","Wien war do?","Meng Schwëster."],
 ["fy","Wa wie it?","Myn suster."],
 ["ha","Wace ce?","Ita ce Amina."],
 ["yo","Ta ni?","Òun ni Adé."],
 ["ig","Ọ bụ onye?","Ọ bụ Ada."],
 ["zu","Ubani lowo?","Ngu Thandi."],
 ["so","Waa kuma?","Waa Ayaan."],
 ["rw","Ni nde?","Ni Aline."],
 ["mi","Ko wai?","Ko Mere."],
 ["sm","O ai?","O Sina."],
 ["mg","Iza izany?","I Soa."],
 ["ps","دا څوک دی؟","زما ورور."],
 ["sd","اهو ڪير آهي؟","منهنجي ڀيڻ."],
 ["sa","कः आगतः?","मम भ्राता।"],
 ["bo","ཁོ་སུ་རེད？","ངའི་ཨ་ཅེ་རེད།"],
 ["tl","Sino iyon?","Si Rosa."],
 ["jv","Sapa kuwi?","Iku Budi."],
 ["su","Saha éta?","Éta Dedi."],
 ["ug","بۇ كىم؟","مېنىڭ ئاكام."],
 ["gd","Cò bha ann?","Mo phiuthar."],
 ["nb","Hvem var det?","Det var Ingrid."],
 ["nn","Kven var det?","Det var Kari."]
];
assert.deepEqual([...new Set([...samples,...more].map(r=>r[0]))].sort(),Array.from(api.codes).sort());
for(const [lang,q,a] of more){
 assert.equal(api.detect(cues([q,a]),"",lang).length,1,lang);
 assert.equal(api.detect(cues([a,q,a]),"",lang).length,0,lang)
}
console.log("PASS each of "+api.codes.length+" language rules exercised, synthetic positives and earlier-disclosure checks")

const frame=["አሸናፊው ማን ነው?","አሸናፊው አበበ ነው።"];
assert.equal(api.detect(cues(frame),"","am")[0].reason,"repeated_question_frame");
assert.equal(api.detect(cues(["አበበ",...frame]),"","am").length,0);
assert.equal(api.detect(cues(["Same question here?","Same question here."]),"","other").length,0);
console.log("PASS structural fallback, prior disclosure and unchanged repeat")
