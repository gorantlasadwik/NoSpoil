"""Run offline test vectors only. Do not retain responses or infer human results."""
import copy, json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
sys.path.insert(0,'research')
from viewer_study import design, evaluate

plan=design(Path('research/pilot-design.csv'))
assert len(plan)==16 and all(len(v)==12 for v in plan.values())
assert evaluate(plan,[])['all']['estimates'] is None
with sync_playwright() as pw:
    for channel in ['chrome','msedge']:
        browser=pw.chromium.launch(channel=channel,headless=True,args=['--mute-audio'])
        try:
            ctx=browser.new_context(offline=True,viewport={'width':320,'height':740})
            page=ctx.new_page()
            page.set_default_timeout(5000)
            errors=[]
            page.on('request',lambda r:errors.append('network') if r.url.startswith(('http','ws')) else None)
            page.on('pageerror',lambda e:errors.append(str(e)))
            page.goto(Path('research/viewer-study.html').resolve().as_uri())
            page.evaluate(Path('research/lab/a11y/node_modules/axe-core/axe.min.js').read_text('utf8'))
            def check():
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                issues=page.evaluate("""async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});return r.violations.map(v=>v.id)}""")
                assert not issues,issues
            check()
            def start():
                page.fill('#session','1')
                page.select_option('#dependent','1')
                page.click('#begin button')
                expect(page.locator('#trial')).to_be_hidden()
                page.check('#consent')
                page.locator('#begin button').press('Enter')
                expect(page.locator('#trial')).to_be_visible()
            start()
            page.click('#trial button')
            expect(page.locator('#heading')).to_have_text('Clip 1 of 12')
            check()
            def fill():
                page.evaluate("""()=>{for(const n of document.querySelectorAll('#trial select'))n.value='1'}""")
                page.locator('#trial button').press('Enter')
            fill()
            page.click('#withdraw')
            assert page.evaluate("!record&&!$('consent').checked&&!$('session').value")
            start()
            for i in range(12):
                expect(page.locator('#heading')).to_have_text(f'Clip {i+1} of 12')
                assert page.evaluate("!$('early').value")
                fill()
            expect(page.locator('#finish')).to_be_visible()
            check()
            with page.expect_download() as dl:page.click('#save')
            sample=json.loads(dl.value.path().read_bytes())
            dl.value.delete()
            page.click('#withdraw')
            assert page.evaluate("record===null&&!localStorage.length&&!sessionStorage.length")
            assert not errors,errors
            print('PASS',channel,browser.version,'offline consent, incomplete form, withdrawal, 12 keyboard submissions, narrow view, axe, private round trip')
        finally:browser.close()
assert evaluate(plan,[sample],100)['all']['estimates'] is None
def reject(items):
    try:evaluate(plan,items,100)
    except ValueError:return
    raise AssertionError('invalid response accepted')
reject([sample,sample])
for key,value in [('consent',False),('participant',True),('participant',999),('caption_dependent','false'),('name','test'),('responses',[])]:
    reject([{**sample,key:value}])
for key,value in [('order',2),('early',True),('comprehension',2),('preference',6),('comfort',0),('distraction',-1),('text','test')]:
    row=copy.deepcopy(sample)
    row['responses'][0][key]=value
    reject([row])
vectors=[dict(sample,participant=n,caption_dependent=n%2==0) for n in plan]
report=evaluate(plan,vectors,100)
assert report['complete'] and not report['promotion'] and report['caption_dependent']['participants']==8
for group in ('all','caption_dependent'):
    assert report[group]['estimates']['early']['difference']==0
    assert report['checks'][group]['early_disclosure_upper_below_zero'] is False
    assert report['checks'][group]['comprehension_lower_above_minus_5pp'] is True
    assert report[group]['estimates']['comprehension']['interval95']['lower']==0
assert 'session-' not in json.dumps(report)
print('PASS 14 invalid inputs rejected, empty and tiny group suppression, interval arithmetic and no automatic promotion')
