"""Replay public subtitle bytes locally in the unpacked Companion. No captions in output."""
from pathlib import Path
import os, hashlib, json, tempfile, zipfile, re, time
from playwright.sync_api import sync_playwright

base=Path("research/lab/dialogue-open")
archive=Path("build/NoSpoil-companion-local.zip")
digest=lambda data:hashlib.sha256(data).hexdigest()
entries=[r for r in json.loads((base/'manifest.json').read_bytes()) if 'digest' in r]
assert len([r for r in entries if r['work']=='tos'])==22
# Synthetic suffixes only. Do not claim that a translated film cue is a spoiler.
# Each prompt is exercised after three non-overlapping windows of the real track.
probes=[
 ('en','Her sister was the impostor.','the impostor.','Her sister was never the impostor.'),
 ('te','మన అమ్మే అసలు ద్రోహి.','అసలు ద్రోహి.','మన అమ్మ ద్రోహి కాదు.'),
 ('mixed','మా నాన్న was the real mastermind.','the real mastermind.','మా నాన్న was not the real mastermind.'),
 ('hi','मेरी बहन ही चोर थी।','चोर थी।','मेरी बहन चोर नहीं थी।'),
 ('ta','என் தம்பி தான் திருடன்.','திருடன்.','என் தம்பி திருடன் இல்லை.'),
 ('kn','ನನ್ನ ಅಣ್ಣ ದ್ರೋಹಿ.','ದ್ರೋಹಿ.','ನನ್ನ ಅಣ್ಣ ದ್ರೋಹಿ ಅಲ್ಲ.'),
 ('ml','എന്റെ ചേട്ടൻ കള്ളൻ.','കള്ളൻ.','എന്റെ ചേട്ടൻ കള്ളൻ അല്ല.'),
 ('bn','আমার ভাই চোর।','চোর।','আমার ভাই চোর নয়।'),
 ('fr','Mon frère était le traître.','le traître.','Mon frère ne fut pas le traître.'),
 ('de','Meine Schwester ist die Täterin.','die Täterin.','Meine Schwester ist nicht die Täterin.'),
 ('es','Mi padre fue el traidor.','el traidor.','Mi padre no fue el traidor.'),
 ('pt','Minha irmã era a culpada.','a culpada.','Minha irmã não era a culpada.'),
 ('it','Mio fratello era il traditore.','il traditore.','Mio fratello non era il traditore.'),
 ('ru','Моя сестра — убийца.','убийца.','Моя сестра не убийца.'),
 ('ar','أختي هي القاتلة.','القاتلة.','أختي ليست القاتلة.'),
 ('zh','我的弟弟是叛徒。','叛徒。','我的弟弟不是叛徒。'),
 ('ja','私の姉は裏切り者だった。','裏切り者だった。','私の姉は裏切り者ではない。'),
 ('ko','내 오빠가 배신자입니다.','배신자입니다.','내 오빠는 배신자가 아니다.')
]
def probe(page):
    return page.evaluate("""probes=>probes.map(([lang,text,answer,neg])=>{
      let hits=0,controls=0,badSpan=0;
      for(const end of [12,36,60]){
        const context=cues.slice(end-12,end);
        const start=Math.max(...context.map(c=>c.end))+6000000;
        const test={text,start,end:start+2000000,id:10001};
        const last=(...more)=>dialogueReview.detect([...context,...more],"",lang).find(f=>f.cue===more.at(-1).id);
        const flag=last(test);
        if(flag){
          hits++;
          if(!flag.review_only||dialogueReview.excerpt(text,flag)?.[1]!==answer)badSpan++
        }
        if(last({...test,text:neg}))controls++;
        if(last(test,{...test,start:start+3000000,end:start+5000000,id:10002}))controls++
      }
      return {lang,hits,badSpan,controls}
    })""",probes)

def replay(pw,exe,kind):
    with tempfile.TemporaryDirectory() as folder:
        root=Path(folder)/'addon'
        with zipfile.ZipFile(archive) as z:z.extractall(root)
        ctx=pw.chromium.launch_persistent_context(Path(folder)/'profile',executable_path=exe,
            args=['--enable-unsafe-extension-debugging',f'--disable-extensions-except={root}',f'--load-extension={root}','--disable-background-networking'])
        try:
            cdp=ctx.browser.new_browser_cdp_session()
            ext=next(e for e in cdp.send('Extensions.getExtensions')['extensions'] if e['name']=='NoSpoil Companion')
            net=[]
            def block(route):
                net.append(1)
                route.abort()
            ctx.route(re.compile('^https?://'),block)
            ctx.set_offline(True)
            page=ctx.pages[0]
            page.goto('chrome-extension://'+ext['id']+'/companion.html')
            page.set_default_timeout(4500)
            errors=[]
            page.on('pageerror',lambda error:errors.append(1))
            results=[]
            for e in entries:
                file=base/(e['work']+'-'+e['lang']+'.srt')
                data=file.read_bytes()
                assert digest(data)==e['digest']
                source=data.decode('utf-16' if data[:2] in (b'\xff\xfe',b'\xfe\xff') else 'utf-8-sig')
                expected=len(re.findall(r'\d\s*-{1,2}>\s*\d',source))
                gaps=len(re.findall(r'(?m)^\d+\n[^\n]*-->\s*[0-9:,]+(?:\n){2,}(?=\d+\n\d\d:)',source))
                assert gaps==0 or (e['lang']=='fa' and gaps==4)
                marker=page.evaluate("loadId")
                page.set_input_files('#file',file)
                end=time.monotonic()+6
                while time.monotonic()<end:
                    result=page.evaluate("""()=>({id:loadId,ready:!!reviewFlags,
                        count:cues.length,flags:reviewFlags?.length,valid:cues.every(c=>c.text&&!c.text.includes('\\ufffd')),
                        quiet:!visible&&!$('caption').textContent,reason:$('info').textContent})""")
                    if result['id']>marker and (result['ready'] or 'No usable' in result['reason']):break
                    page.wait_for_timeout(25)
                ok=result['count']==expected-gaps and result['ready'] and result['valid'] and result['quiet']
                if ok:
                    with page.expect_download() as dl:page.click('#save')
                    assert dl.value.path().read_bytes()==data
                    if gaps:
                        assert 'skipped' in result['reason']
                        with page.expect_download() as dl:page.click('#saveCopy')
                        assert dl.value.path().read_bytes().decode('utf8').strip().split('\n\n')==[b for b in re.split(r'\n\n+',source.strip()) if len(b.splitlines())>2]
                if not ok:print(kind,e['lang'],expected,result)
                results.append(dict(**e,context=probe(page) if ok and e['work']=='tos' else [],expected=expected,gaps=gaps,count=result['count'],flags=result.get('flags'),ok=ok))
            assert not net and not errors,(len(net),len(errors))
            print(kind,ctx.browser.version,len(results),'files',sum(r['count'] for r in results),'cues',sum(r['flags'] or 0 for r in results),'suggestions, zero HTTP')
            return results
        finally:ctx.close()
with sync_playwright() as pw:
    print(digest(archive.read_bytes()))
    a=replay(pw,Path(os.environ['LOCALAPPDATA'])/'ms-playwright/chromium-1248/chrome-win64/chrome.exe','chromium')
    b=replay(pw,Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),'edge')
    assert a==b and all(r['ok'] for r in a)
    unique={r['digest']:r for r in a if r['work']=='tos'}
    contexts=[row for r in unique.values() for row in r['context']]
    print('Synthetic probes',sum(row['hits'] for row in contexts),'of',3*len(contexts),'bad spans',sum(row['badSpan'] for row in contexts),'alerts',sum(row['controls'] for row in contexts),'of',6*len(contexts))
    print('Abstentions by language',{lang:sum(3-row['hits'] for row in contexts if row['lang']==lang) for lang,*_ in probes})
    assert all(not row['badSpan'] and not row['controls'] for row in contexts)
    (Path('build/local-checks')/'translations.json').write_text(json.dumps(dict(package=digest(archive.read_bytes()),imports=a),indent=2),encoding='utf8')
    print('PASS',len(set(r['digest'] for r in a)),'distinct inputs, all nonempty cue counts and original bytes verified, offline scans agree')
