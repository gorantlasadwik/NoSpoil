"""Exercise automatic multilingual review on the packaged editor, and its stale state boundaries."""
from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import json,ast
def srt(lines):
    return ''.join(f'{i+1}\n00:00:{i*3:02},000 --> 00:00:{i*3+3:02},000\n{x}\n\n' for i,x in enumerate(lines)).encode()
def fixture(lines):
    return dict(name='local.srt',mimeType='text/plain',buffer=srt(lines))
def negatives():
    for name,key in [('challenge','controls'),('precision','cases')]:
        tree=ast.parse(Path('research',name+'.py').read_text('utf-8-sig'))
        for node in tree.body:
            if isinstance(node,ast.Assign) and isinstance(node.targets[0],ast.Name) and node.targets[0].id==key:
                for pair in ast.literal_eval(node.value):
                    if len(pair)==2 or pair[2] is None:yield list(pair[:2])
with sync_playwright() as pw:
 for channel in ('chrome','msedge'):
    b=pw.chromium.launch(channel=channel,headless=True,args=['--mute-audio'])
    p=b.new_page(offline=True)
    p.set_default_timeout(12000)
    L=p.locator;errors=[];outside=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.on('request',lambda r:outside.append(r.url) if r.url.startswith('http') else None)
    p.goto(Path('build/desktop/index.html').absolute().as_uri())
    p.set_input_files('#track',fixture(['ఎవరు?','నా అక్క.','¿Quién era?','Era Luz.','誰？','私の姉。']))
    expect(L('#trackState')).to_contain_text('6 cues')
    expect(L('#dialogueStatus')).to_be_empty()
    assert not L('#list option').count()
    p.click('#edit');p.click('button[value=ok]')
    expect(L('#dialogueStatus')).to_contain_text('3 review flags')
    for n in [2,4,6,2]:
        p.click('#nextDialogue');expect(L('#list')).to_have_value(str(n))
        assert not p.input_value('#mark') and L('#approve').is_disabled()
        if channel=='chrome' and n==2:
            assert L('#dialogue mark').text_content()=='నా అక్క.'
            L('#dialogue').evaluate("el=>el.scrollIntoView({block:'center'})")
            p.screenshot(path='evidence/editor-08.png')
    p.click('#ignoreDialogue')
    expect(L('#dialogueStatus')).to_contain_text('2 review flags')
    p.check('#forced')
    expect(L('#nextDialogue')).to_be_disabled()
    p.uncheck('#forced')
    p.click('#detect')
    expect(L('#scanNote')).to_contain_text('Protected')
    expect(L('#tryHint')).to_be_hidden()
    p.set_input_files('#track',fixture(['አሸናፊው ማን ነው?','አሸናፊው አበበ ነው።']))
    expect(L('#trackState')).to_contain_text('2 cues')
    p.select_option('#written','am')
    expect(L('#dialogueStatus')).to_contain_text('1 review flag')
    p.click('#nextDialogue')
    expect(L('#dialogueStatus')).to_contain_text('repeated question frame')
    p.click('#view')
    expect(L('#dialogueStatus')).to_be_empty()
    assert 'አበበ' not in L('body').text_content() and not L('#list option').count()
    ctrl=list(negatives())
    assert len(ctrl)>=40
    flagged=p.evaluate("""cases=>cases.map((lines,i)=>dialogueReview.detect(lines.map((text,k)=>({id:k+1,text,start:k*3000000,end:(k+1)*3000000})),"","en").length?i:null).filter(x=>x!==null)""",ctrl)
    assert not flagged,[ctrl[i] for i in flagged]
    assert not errors and not outside,(errors,len(outside))
    print('PASS',channel,'multilingual automatic queue, 4 scripts, cycle, forced mode, dismissal, stale reset,',len(ctrl),'English negative controls')
    b.close()
