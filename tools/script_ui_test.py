"""Editor-only cues, no disclosure in the viewer."""
from playwright.sync_api import sync_playwright,expect
from pathlib import Path
with sync_playwright() as pw:
 for channel in ['chrome','msedge']:
    b=pw.chromium.launch(channel=channel,headless=True)
    page=b.new_page(offline=True)
    page.set_default_timeout(3500)
    page.goto(Path('build/desktop/index.html').absolute().as_uri())
    page.click('#edit');page.click('button[value=ok]')
    L=page.locator
    assert L('#written option').count()>=190 and L('#spoken option').count()>=190
    for q,a,label,n in [('సాక్షి ఎవరు?','ఆ సాక్షి నా అక్క.','Telugu',3),
       ('ఆ caller ఎవరు?','ఆ caller మన principal.','Telugu + Latin',3),
       ('Aa caller evaro telusaa?','Mana principal.','Latin',1),
       ('Who called?','Mana principal called.','Latin',0),
       ('సాక్షి ఎవరు?','ఆ సాక్షి నా అక్క కాదు.','Telugu',0),
       ('ఆ principal ఎవరు?','మన principal.','Telugu + Latin',0),
       ('कौन?','मेरी बहन।','Devanagari',0),('من؟','أختي','Arabic',0),
       ('誰？','姉です。','Han',0)]:
        data=f'1\n00:00:00,000 --> 00:00:02,000\n{q}\n\n2\n00:00:02,000 --> 00:00:06,000\n{a}\n'
        page.set_input_files('#track',dict(name='script.srt',mimeType='text/plain',buffer=data.encode()))
        expect(L('#list option').last).to_contain_text(a)
        page.select_option('#list','2')
        expect(L('#scriptReview')).to_contain_text(label)
        hint=L('#scriptReview').inner_text()
        assert ('Possible' in hint)==bool(n) and (not n or 'word '+str(n) in hint),hint
        assert not L('#mark').input_value() and L('#approve').is_disabled()
    page.click('#view')
    expect(L('#scriptReview')).to_be_empty()
    assert not L('#dialogue').text_content()
    print('PASS',channel,'9 language controls, no automatic mark, reviewer text cleared')
    b.close()
