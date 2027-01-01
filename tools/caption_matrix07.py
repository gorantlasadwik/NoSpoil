"""Opt-in network integration test. Official project subtitles, no private title or transcript output.
The two source domains are pregranted only in a disposable profile. Keep only digests and counts.
"""
import sys,os,tempfile,hashlib,json,zipfile,time
from pathlib import Path
from playwright.sync_api import sync_playwright
if __name__=='__main__':
    if sys.argv[1:]!=['--live-blender']:sys.exit('Pass --live-blender to check the two Blender Open Movie subtitle catalogs')
    browser=Path(os.environ['LOCALAPPDATA'])/'ms-playwright/chromium-1248/chrome-win64/chrome.exe'
    with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
        tmp=Path(td)
        folder=tmp/'addon'
        with zipfile.ZipFile('build/NoSpoil-companion-0.8.1.zip') as z:z.extractall(folder)
        manifest=folder/'manifest.json'
        m=json.loads(manifest.read_bytes())
        m['host_permissions']=[h for h in m.pop('optional_host_permissions') if '.blender.org/' in h]
        assert len(m['host_permissions'])==2
        manifest.write_text(json.dumps(m))
        ctx=pw.chromium.launch_persistent_context(tmp/'profile',executable_path=browser,headless=True,
            args=[f'--disable-extensions-except={folder}',f'--load-extension={folder}','--disable-background-networking','--mute-audio'])
        try:
            page=ctx.pages[0]
            key=hashlib.sha256(str(folder).encode('utf-16le')).hexdigest()[:32]
            page.goto('chrome-extension://'+''.join(chr(97+int(c,16)) for c in key)+'/companion.html')
            page.wait_for_function('typeof blenderFiles==="function"')
            result=page.evaluate("""()=>['Sintel','Tears of Steel'].flatMap(title=>
                [...new Set([...Array.from(document.querySelector('#language').options,o=>o.value),'pt-br','zh-hans','zh-hant'])]
                .flatMap(language=>blenderFiles({title,language}).map(item=>({title,language,url:item.id}))))""")
            assert len(result)>20
            print(ctx.browser.version,len(result),'routes')
            memo={}
            for row in result:
                url=row['url']
                if url not in memo:
                    assert url.startswith(('https://durian.blender.org/wp-content/content/subtitles/','https://download.blender.org/demo/movies/ToS/subtitles/'))
                    info=page.evaluate(r"""async({url,language})=>{
                      let bytes;
                      try{bytes=await publicBytes(url,true)}catch(e){return {error:e.name}}
                      const sha=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),x=>x.toString(16).padStart(2,'0')).join('');
                      await loadText(bytes);
                      const automatic=cues.length>0;
                      const legacy=!automatic&&document.querySelector('#info').textContent.includes('encoding');
                      if(legacy&&['pt','it','no'].includes(language))await loadText(bytes,null,false,language==='it'?'macintosh':'windows-1252');
                      if(!cues.length){
                       const text=new TextDecoder().decode(bytes);
                       const sep=text.split(/\r?\n/).filter(s=>s.includes("-->")||s.includes("->"));
                       const stamp=sep.find(l=>!/^\s*\d\d:\d\d:\d\d,\d{3}\s+-->\s+\d\d:\d\d:\d\d,\d{3}/u.test(l));
                       return {message:document.querySelector('#info').textContent,error:legacy?"encoding_review":"track_refused",sha,timingLines:sep.length,unusualClock:stamp?.match(/^[\s0-9:.,>\-]+$/u)?stamp.trim().slice(0,44):null,controls:/[\x00-\x08]/u.test(text)};
                      }

                      const flags=dialogueReview.detect(cues,'',language);
                      if(flags.some(f=>!f.review_only||'time' in f))throw Error('unsafe');
                      return {sha,automatic,manualEncoding:legacy?(language==='it'?'macintosh':'windows-1252'):null,compatibleCopy:!!adjusted,cues:cues.length,flags:flags.length,protected:cues.filter(c=>c.protected&&c.protected!=='script_review').length};
                    }""",row)
                    memo[url]=info
                    time.sleep(4)
                row.update(memo[url])
                print(row['title'],row['language'],row.get('error') or row['cues'],flush=True)
            record=dict(browser=ctx.browser.version,distinct_files=len(memo),automatic=sum(bool(x.get('automatic')) for x in memo.values()),parsed=sum('cues' in x for x in memo.values()),cues=sum(x.get('cues',0) for x in memo.values()),flags=sum(x.get('flags',0) for x in memo.values()),labels=False,rows=result)
            print({k:v for k,v in record.items() if k!='rows'})
            Path('evidence/caption-matrix-081.json').write_text(json.dumps(record,indent=2))
        finally:ctx.close()
