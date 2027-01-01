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
