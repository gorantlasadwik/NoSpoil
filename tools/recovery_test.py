"""Opt-in browser recovery, binding, no dialogue and explicit erasure."""
from playwright.sync_api import sync_playwright,expect
from pathlib import Path
with sync_playwright() as p:
 for channel in ('chrome','msedge'):
    b=p.chromium.launch(channel=channel,headless=True,args=['--mute-audio'])
    page=b.new_page(offline=True)
    page.set_default_timeout(5000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(Path('build/desktop/index.html').absolute().as_uri())
    def open_editor():
        page.set_input_files('#media','research/lab/demo.mp4')
        expect(page.locator('#status')).to_have_text('Ready')
        page.set_input_files('#track','fixtures/witness.srt')
        expect(page.locator('#trackState')).to_contain_text('1 cues')
        page.click('#edit');page.click('button[value=ok]')
        expect(page.locator('#mark')).to_be_visible()
        page.get_by_text('Recover timing edits',exact=True).click()
    open_editor()
    page.fill('#mark','15.100');page.click('#approve')
    assert page.evaluate("sessionStorage.length")==0
    page.check('#checkpoint')
    page.click('#lock')
    stored=page.evaluate("sessionStorage.getItem('nospoil-timing-v1')")
    assert stored and 'sister' not in stored and 'demo.mp4' not in stored and 'witness' not in stored
    page.reload()
    expect(page.locator('[value=original]')).to_be_checked()
    assert 'sister' not in page.locator('body').text_content()
    open_editor()
    page.fill('#edition','cut-b');page.click('#recover')
    expect(page.locator('#status')).to_contain_text('Confirm matching edition')
    page.fill('#edition','Local cut');page.click('#recover')
    expect(page.locator('#mark')).to_have_value('15.100')
    expect(page.locator('#lock')).to_have_text('Unlock')
    page.click('#undo')
    expect(page.locator('#lock')).to_have_text('Lock')
    page.click('#forget')
    assert page.evaluate('sessionStorage.length')==0
    page.reload()
    assert page.evaluate('sessionStorage.length')==0 and not errors,errors
    print('PASS',channel,b.version,'opt-in timing recovery, edition mismatch refusal, viewer exclusion, lock, undo, deletion')
    page.close();b.close()
