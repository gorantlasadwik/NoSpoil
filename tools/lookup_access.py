from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import json
axe=Path('research/lab/a11y/node_modules/axe-core/axe.min.js').read_text('utf8')
results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='chrome',headless=True)
 for width in [1280,390,320]:
    page=b.new_page(viewport={'width':width,'height':860},offline=True)
    page.goto(Path('build/desktop/index.html').resolve().as_uri())
    assert page.evaluate('()=>new Set([...document.querySelectorAll("[id]")].map(e=>e.id)).size===document.querySelectorAll("[id]").length')
    page.click('#findOnline')
    frame=page.frame_locator('#catalogFrame iframe')
    expect(frame.locator('#sendTrack')).to_be_visible()
    f=page.frames[1]
    f.evaluate(axe)
    row=f.evaluate("""async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}});
        return {viewport:innerWidth,scroll:document.documentElement.scrollWidth,checks:r.passes.length,manual:r.incomplete.map(i=>i.id),
        violations:r.violations.map(v=>({id:v.id,impact:v.impact,targets:v.nodes.map(n=>n.target)}))}}""")
    row['outer']=width
    print(row,flush=True)
    results.append(row)
    page.screenshot(path='build/lookup-'+str(width)+'.png')
    page.close()
 b.close()
Path('build/lookup-axe.json').write_text(json.dumps(results,indent=2))
assert all(r['scroll']<=r['viewport'] and not r['violations'] for r in results)
