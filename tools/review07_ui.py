"""Exercise real packed desktop workers, disposal and literal local rules."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
import time, json
def stamp(sec):
    return f'{sec//3600:02d}:{sec%3600//60:02d}:{sec%60:02d},000'
def fixture(lines):
    data='\n'.join(f'{i+1}\n{stamp(2*i)} --> {stamp(2*i+2)}\n{line}\n' for i,line in enumerate(lines))
    return dict(name='fixture.srt',mimeType='text/plain',buffer=data.encode())

with sync_playwright() as pw:
    for channel in ('chrome','msedge'):
        browser=pw.chromium.launch(channel=channel,headless=True,args=['--mute-audio'])
        p=browser.new_page(offline=True)
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda req:errors.append(req.url) if req.url.startswith(('http','ws')) else None)
        p.set_default_timeout(15000)
        p.goto(Path('build/desktop/index.html').resolve().as_uri())
        L=p.locator
        p.click('#edit');p.click('button[value=ok]')
        p.select_option('#written','other')
        p.set_input_files('#track',fixture(['Zora ven?','Rin Lira.','Zora?','Rin av Nilo.']))
        expect(L('#trackState')).to_contain_text('4 cues')
        p.get_by_text('Add a dialogue rule for any language',exact=True).click()
        p.fill('#ruleQuestion','zora | va')
        p.click('#reviewLanguages')
        expect(L('#dialogueStatus')).to_contain_text('Enter both')
        p.fill('#ruleAnswer','rin')
        p.fill('#ruleExclude','av')
        p.click('#reviewLanguages')
        expect(L('#dialogueStatus')).to_contain_text('1 review flag')
        expect(L('#dialogueStatus')).to_contain_text('custom')
        expect(L('#list')).to_have_value('2')
        expect(L('#mark')).to_have_value('')
        expect(L('#approve')).to_be_disabled()
        p.select_option('#written','mixed')
        lines=['Normal line.']*4998+['Who was it?','అది మా చెల్లి.']
        t=time.monotonic()
        p.set_input_files('#track',fixture(lines))
        expect(L('#trackState')).to_contain_text('5000 cues')
        expect(L('#dialogueStatus')).to_contain_text('1 review flag')
        elapsed=time.monotonic()-t
        expect(L('#ruleQuestion')).to_have_value('')
        p.click('#nextDialogue')
        expect(L('#list')).to_have_value('5000')
        expect(L('#dialogue mark')).to_have_count(1)
        assert p.text_content('#dialogue mark')==p.text_content('#dialogue')
        expect(L('#dialogueStatus')).to_contain_text('en → te')
        assert not p.input_value('#mark')
        assert p.evaluate("""()=>{
            scanDialogue(false);
            const old=activeScan;
            if(!old)return false;
            document.querySelector('#forced').click();
            old.worker.onmessage({data:[{cue:1,reason:'stale'}]});
            return activeScan===null&&dialogueFlags.length===0
        }""")
        expect(L('#nextDialogue')).to_be_disabled()
        expect(L('#dialogue mark')).to_have_count(0)
        p.uncheck('#forced')
        expect(L('#dialogueStatus')).to_contain_text('1 review flag')
        watch='A\u030asa'
        p.set_input_files('#track',fixture(['లేఖ '+watch+' దగ్గర.','Who was it? It was my sister.']))
        expect(L('#trackState')).to_contain_text('2 cues')
        p.get_by_text('Flag specific names or phrases',exact=True).click()
        p.fill('#watchTerms','Åsa')
        p.click('#reviewLanguages')
        expect(L('#dialogueStatus')).to_contain_text('2 review flags')
        assert p.text_content('#dialogue mark')==watch
        assert p.text_content('#dialogue')=='లేఖ '+watch+' దగ్గర.'
        p.click('#nextDialogue')
        assert p.text_content('#dialogue mark')=='It was my sister.'
        assert p.text_content('#dialogue')=='Who was it? It was my sister.'
        p.click('#ignoreDialogue')
        expect(L('#dialogue mark')).to_have_count(0)
        p.evaluate("""()=>{
          const node=document.querySelector('#written');
          node.value='mixed';node.dispatchEvent(new Event('change'));
          document.querySelector('#ruleQuestion').value='private';
          document.querySelector('#view').click();
        }""")
        expect(L('#desk')).to_be_hidden()
        expect(L('#dialogueStatus')).to_be_empty()
        expect(L('#ruleQuestion')).to_have_value('')
        assert p.evaluate("activeScan===null && !dialogueFlags.length && project.marks.length===0")
        assert not errors,errors
        print('PASS',channel,browser.version,'custom rules, grapheme-safe highlight, 5000 cues, mixed answer, stale response, forced mode, viewer reset, zero marks and requests, load + scan ms',round(elapsed*1000),flush=True)
        browser.close()
