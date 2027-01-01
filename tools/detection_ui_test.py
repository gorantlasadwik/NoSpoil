"""Exercise native-to-Wasm parity with real decoded file input on both browsers."""
from playwright.sync_api import sync_playwright,expect
import json,hashlib
from pathlib import Path
lab=Path('research/lab/review30')
rows=list(map(json.loads,Path('evidence/detection-predictions.jsonl').read_text().splitlines()))
with sync_playwright() as p:
 for channel in ['chrome','msedge']:
    browser=p.chromium.launch(channel=channel,headless=True,args=['--mute-audio'])
    page=browser.new_page(offline=True)
    errors=[];requests=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:requests.append(r.url) if r.url.startswith('http') else None)
    page.goto(Path('build/desktop/index.html').absolute().as_uri())
    page.set_default_timeout(6000)
    page.click('#edit');page.click('button[value=ok]')
    page.check('#listen')
    positives=0;deltas=[]
    for row in rows:
        key=row['id']
        page.set_input_files('#media',lab/(key+'.wav'))
        expect(page.locator('#status')).to_have_text('Ready')
        page.set_input_files('#track',lab/(key+'.srt'))
        expect(page.locator('#trackState')).to_contain_text('2 cues')
        page.click('#detect')
        expect(page.locator('#suggestions')).to_be_visible()
        assert page.locator('#mark').input_value()=='' and page.locator('#approve').is_disabled()
        assert page.locator('#undo').is_disabled()
        if row['estimated_us'] is None:
            expect(page.locator('#scanNote')).to_contain_text('0 suggestions')
            assert page.locator('#tryHint').is_disabled()
            continue
        positives+=1
        page.click('#tryHint')
        expect(page.locator('#approve')).to_be_enabled()
        assert int(page.locator('#word').input_value())==row['review']['word']
        estimate=float(page.locator('#mark').input_value())*1e6
        deltas.append(abs(estimate-row['estimated_us'])/1000)
        assert deltas[-1]<=40
        if positives==1:
            page.click('#approve')
            expect(page.locator('#scanNote')).to_contain_text('0 suggestions')
            with page.expect_download() as event:page.click('#export')
            data=event.value.path().read_bytes()
            assert data.count(b'-->')==3
            page.click('#undo')
            page.click('#tryHint')
            page.fill('#edition','another edition')
            assert page.locator('#suggestions').is_hidden()
            assert page.locator('#approve').is_disabled() and page.locator('#mark').input_value()==''
            page.check('#forced');page.click('#detect')
            expect(page.locator('#scanNote')).to_contain_text('Protected')
            page.uncheck('#forced')
            page.uncheck('#listen');page.click('#detect')
            expect(page.locator('#suggestions')).to_be_visible()
            page.click('#tryHint')
            assert page.locator('#approve').is_disabled() and page.locator('#mark').input_value()==''
            page.click('#skipHint')
            expect(page.locator('#scanNote')).to_contain_text('0 suggestions')
            page.check('#listen')
    bilingual='1\n00:00:00,000 --> 00:00:02,000\nWho was it?\n\n2\n00:00:02,000 --> 00:00:07,000\nIt was the captain.\n\n3\n00:00:08,000 --> 00:00:10,000\nతెలుగు\n'
    page.set_input_files('#track',dict(name='sample.draft.srt',mimeType='text/plain',buffer=bilingual.encode()))
    expect(page.locator('#trackState')).to_contain_text('Telugu detected')
    page.click('#detect')
    expect(page.locator('#scanNote')).to_contain_text('Protected')
    page.set_input_files('#track',lab/(key+'.srt'))
    expect(page.locator('#trackState')).to_contain_text('2 cues')
    page.click('#detect')
    expect(page.locator('#suggestions')).to_be_visible()
    print('PASS',channel,'mixed track timing protected and English reset')
    page.uncheck('#listen')
    page.select_option('#contextDepth','2')
    for prior,count in [('The courier did it.',0),('I have no idea.',1)]:
        lines=[prior,'Wait a moment.','Tell me again.','Who set the trap?','It was the courier.']
        text=''.join(f'{i+1}\n00:00:{i*5:02},000 --> 00:00:{(i+1)*5:02},000\n{line}\n\n' for i,line in enumerate(lines))
        page.set_input_files('#track',dict(name='history.srt',mimeType='text/plain',buffer=text.encode()))
        expect(page.locator('#trackState')).to_contain_text('5 cues')
        page.click('#detect')
        expect(page.locator('#scanNote')).to_contain_text(str(count)+' suggestions')
    print('PASS',channel,'earlier disclosure veto in two-cue mode')
    page.click('#view')
    assert page.locator('#list option').count()==0 and page.locator('#whyHint').text_content()==''
    assert not errors and not requests,(errors,requests)
    print('PASS',channel,browser.version,len(rows),'tracks',positives,'candidates, max decoder delta ms',max(deltas),'no automatic approval, forced protection, stale edition, export, undo, dismissal, no page network',flush=True)
    browser.close()
