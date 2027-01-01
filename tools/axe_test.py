"""Offline accessibility rules. The tool script only runs in the test profile."""
from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import json
axe=Path('research/lab/a11y/node_modules/axe-core/axe.min.js').read_text('utf8')
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',headless=True,args=['--mute-audio'])
    page=b.new_page(offline=True)
    page.goto(Path('build/desktop/index.html').absolute().as_uri())
    page.evaluate(axe)
    results={}
    for state in ['viewer','warning','editor','expanded','narrow']:
        if state=='warning':
            page.set_input_files('#track','fixtures/witness.srt')
            expect(page.locator('#trackState')).to_contain_text('1 cues')
            page.click('#edit')
        if state=='editor':
            page.click('button[value=ok]')
            expect(page.locator('#mark')).to_be_visible()
        if state=='expanded':
            page.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)")
            page.fill('#mark','15.100')
            expect(page.locator('#approve')).to_be_enabled()
        if state=='narrow':page.set_viewport_size({'width':320,'height':700})
        data=page.evaluate("""async()=>{
           const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}});
           return {version:axe.version,checks:r.passes.length,manual:r.incomplete.map(i=>({id:i.id,targets:i.nodes.map(n=>n.target)})),
           violations:r.violations.map(v=>({id:v.id,impact:v.impact,targets:v.nodes.map(n=>n.target)}))}
        }""")
        print(state,data,flush=True)
        results[state]=data
    Path('evidence/axe-081.json').write_text(json.dumps(results,indent=2))
    page.close();b.close()
    assert not any(r['violations'] for r in results.values())
