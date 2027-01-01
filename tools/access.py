"""Keyboard and scaled-layout probes. No screen reader or physical phone simulated."""
from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import json
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome',headless=True,args=['--mute-audio'])
    for width in [1280,640,390,320]:
        page=b.new_page(offline=True,viewport={'width':width,'height':830})
        page.goto(Path('build/desktop/index.html').absolute().as_uri())
        assert page.evaluate('document.body.scrollWidth<=innerWidth')
        page.set_input_files('#media','research/lab/demo.mp4')
        expect(page.locator('#status')).to_have_text("Ready")
        page.set_input_files('#track','research/lab/demo.srt')
        expect(page.locator('#trackState')).to_contain_text('4 cues')
        page.keyboard.press('Tab')
        expect(page.locator('#view')).to_be_focused()
        page.keyboard.press('Tab');page.keyboard.press('Enter')
        expect(page.locator('#warning')).to_be_visible()
        page.keyboard.press('Escape')
        expect(page.locator('#desk')).not_to_be_visible()
        page.keyboard.press('Enter');page.keyboard.press('Tab');page.keyboard.press('Enter')
        expect(page.locator('#list')).to_be_focused()
        page.keyboard.press('ArrowDown');page.keyboard.press('Tab');page.keyboard.press('Tab')
        expect(page.locator('#mark')).to_be_focused()
        page.keyboard.type('15.100')
        page.wait_for_timeout(700)
        print('choice',page.locator('#list').input_value(),page.locator('#mark').input_value(),page.locator('#reason').text_content(),flush=True)
        expect(page.locator('#approve')).to_be_enabled()
        for _ in range(3):page.keyboard.press('Tab')
        expect(page.locator('#approve')).to_be_focused()
        page.keyboard.press('Enter')
        expect(page.locator('#undo')).to_be_enabled()
        assert page.evaluate('document.body.scrollWidth<=innerWidth'),width
        page.click('#view')
        page.evaluate("document.querySelector('video').currentTime=13")
        expect(page.locator('#captions')).to_contain_text('my sister')
        page.focus('#size');page.keyboard.press('End')
        page.locator('#stage').scroll_into_view_if_needed()
        page.wait_for_timeout(200)
        box=page.locator('#captions').bounding_box()
        stage=page.locator('#stage').bounding_box()
        print('keyboard and no horizontal overflow',width,'64px caption fits',box['y']>=stage['y'],flush=True)
        assert box['y']>=stage['y']-.1 and box['y']+box['height']<=stage['y']+stage['height']+.1
        if width==390:page.screenshot(path='evidence/narrow-08.png')
        if width==1280:
            page.evaluate("document.body.style.zoom='200%'")
            assert page.evaluate("document.body.scrollWidth<=innerWidth")
        page.close()
    b.close()
