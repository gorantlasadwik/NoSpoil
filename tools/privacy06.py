"""T11. Unique run canaries stay in the local input. No private fixture names in logs."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
import json,secrets,tempfile,threading,time
from jobs import LocalEngine
magic='hidden'+secrets.token_hex(12)
with tempfile.TemporaryDirectory() as td:
    root=Path(td)/magic
    root.mkdir()
    data=f'1\n00:00:01,000 --> 00:00:06,000\nWho was it?\n\n2\n00:00:07,000 --> 00:00:09,000\nIt was {magic}.\n'.encode()
    files=[root/f'{magic}{i}.srt' for i in range(85)]
    for f in files:f.write_bytes(data)
    engine=LocalEngine(Path('build/desktop/nospoil.exe'))
    records=[];stop=threading.Event()
    def log(row):
        records.append(row)
        if row['state']=='progress':stop.set()
    result=engine.run('batch',root,'run',cancel=stop,progress=log)
    assert result.exit_code==3 and not list(root.glob('*.part'))
    assert all(f.read_bytes()==data for f in files)
    assert magic not in json.dumps(records) and str(root) not in str(records)
    print('PASS CLI cancellation, no residual staging, inputs unchanged, SDK progress redacted')
    with sync_playwright() as pw:
        for channel in ['chrome','msedge']:
            b=pw.chromium.launch(channel=channel,headless=True,args=['--disable-background-networking','--mute-audio'])
            ctx=b.new_context(offline=True,accept_downloads=True)
            outside=[];errors=[]
            internal=set()
            def inspect_request(r):
                from urllib.parse import urlsplit,unquote
                url=urlsplit(r.url)
                if url.scheme in ('file','blob','data'):return
                if magic in unquote(r.url) or magic in str(r.post_data) or magic in str(r.headers):outside.append('canary')
                if url.scheme in ('edge','chrome'):internal.add(url.netloc)
                else:outside.append(url.scheme)
            ctx.on('request',inspect_request)
            p=ctx.new_page();p.set_default_timeout(15000)
            p.on('console',lambda m:errors.append(m.text))
            p.on('pageerror',lambda m:errors.append(str(m)))
            p.on('websocket',lambda ws:outside.append('socket'))
            p.goto(Path('build/desktop/index.html').absolute().as_uri())
            p.set_input_files('#track',files[0])
            expect(p.locator('#trackState')).to_contain_text('2 cues')
            p.click('#edit');p.click('button[value=ok]')
            p.get_by_text('Flag specific names or phrases',exact=True).click()
            p.fill('#watchTerms',magic);p.click('#reviewLanguages')
            expect(p.locator('#dialogueStatus')).to_contain_text('first occurrence')
            p.get_by_text('Batch review',exact=True).click()
            p.set_input_files('#many',files)
            p.click('#cancelBatch')
            expect(p.locator('#jobs')).to_be_empty()
            p.click('#view')
            assert not p.input_value('#watchTerms')
            assert magic not in p.locator('body').text_content()
            p.get_by_text('Local processing',exact=True).click()
            p.click('#diagnostics')
            with p.expect_download() as d:p.click('#reportSave')
            report=json.loads(d.value.path().read_bytes())
            assert set(report)=={'version','engine','cues','approved','local','automatic'} and report['cues']==2
            print('Internal browser schemes only',channel,sorted(internal),flush=True)
            assert magic not in json.dumps([report,errors,ctx.storage_state()]) and not outside,([magic in json.dumps(x) for x in [report,errors,ctx.storage_state()]],outside)
            p.click('#clear');p.wait_for_load_state('load')
            expect(p.locator('#trackState')).to_contain_text('Choose')
            assert p.evaluate("!document.querySelector('#track').files.length && !localStorage.length && !sessionStorage.length")
            assert not outside and not errors,(len(errors),len(outside))
            print('PASS',channel,'unique filename and text, batch cancel, viewer exclusion, browser requests, diagnostics, storage and reset')
            ctx.close();b.close()
