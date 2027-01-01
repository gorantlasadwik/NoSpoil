"""Check browser and native draft revision parity, editor-only contents and reports."""
from playwright.sync_api import sync_playwright,expect
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess,sys,json
from correct import revise
cli=Path('target/release/nospoil.exe')
def save(page,button,out):
    with page.expect_download() as d:page.click(button)
    d.value.save_as(out)
with sync_playwright() as playwright:
 for channel in ('chrome','msedge'):
    browser=playwright.chromium.launch(channel=channel,headless=True,args=['--mute-audio'])
    page=browser.new_page(offline=True)
    page.set_default_timeout(5000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(Path('build/desktop/index.html').absolute().as_uri())
    draft=Path('research/lab/new.draft.srt')
    page.set_input_files('#track',draft)
    expect(page.locator('#trackState')).to_contain_text('3 cues')
    page.click('#edit');page.click('button[value=ok]')
    page.select_option('#list','3')
    page.locator('#corrections summary').click()
    page.fill('#draftStart','12.160');page.click('#revise')
    expect(page.locator('#draftStatus')).to_contain_text('neighbouring')
    page.fill('#draftStart','15.100');page.fill('#draftText','PRIVATE_4582.') 
    page.click('#revise')
    expect(page.locator('#draftStatus')).to_contain_text('1 cues')
    page.click('#reverseEdit');expect(page.locator('#draftStatus')).to_contain_text('0 cues')
    page.click('#repeatEdit');expect(page.locator('#draftStatus')).to_contain_text('1 cues')
    with TemporaryDirectory() as d:
        tmp=Path(d);plan=tmp/'plan.json'
        save(page,'#draftPlan',plan);save(page,'#draftCopy',tmp/'viewer.draft.srt')
        revise(draft,plan,tmp/'native.draft.srt')
        assert (tmp/'viewer.draft.srt').read_bytes()==(tmp/'native.draft.srt').read_bytes()
        page.click('#view')
        assert not page.locator('#draftText').input_value()
        assert 'PRIVATE' not in page.locator('body').text_content()
        page.set_input_files('#track','fixtures/witness.srt')
        expect(page.locator('#trackState')).to_contain_text('1 cues')
        page.click('#edit');page.click('button[value=ok]')
        page.fill('#mark','15.100');page.click('#approve')
        page.set_input_files('#track',dict(name="wrong.srt",mimeType="text/plain",buffer=b"bad"))
        expect(page.locator('#status')).to_contain_text('Track unavailable')
        expect(page.locator('#mark')).to_have_value('15.100')
        save(page,'#audit',tmp/'viewer.json')
        subprocess.run([cli,'audit','fixtures/witness.srt','fixtures/golden.json',tmp/'native.json'],capture_output=True,check=True)
        data=(tmp/'viewer.json').read_bytes()
        assert b'sister' not in data and b'Local cut' not in data
        assert json.loads(data)==json.loads((tmp/'native.json').read_bytes())
    assert not errors,errors
    print('PASS',channel,browser.version,'draft conflict, undo/redo, exact native parity, viewer exclusion, bad import retained edits, redacted audit parity')
    page.close();browser.close()
