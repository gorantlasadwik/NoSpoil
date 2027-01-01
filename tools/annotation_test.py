"""Test-only form values in a disposable profile. No study outcomes are retained."""
from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import json,sys,tempfile
sys.path.insert(0,'research')
import corpus
with sync_playwright() as p,tempfile.TemporaryDirectory() as d:
    row=json.loads(Path('research/review30-queue.jsonl').read_bytes().splitlines()[0])
    item=row['id']
    row['text']='Fixture only తెలుగు పదం.'
    src=Path(d)/'empty.jsonl'
    def load(**kw):
        src.write_text(json.dumps({**row,**kw}),encoding='utf8')
        page.set_input_files('#queue',str(src))
    for channel in ['chrome','msedge']:
        b=p.chromium.launch(channel=channel,headless=True,args=['--mute-audio'])
        page=b.new_page(offline=True)
        page.set_default_timeout(6000)
        errors=[];remote=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:remote.append(r.url) if r.url.startswith('http') else None)
        page.goto(Path('research/annotate.html').absolute().as_uri())
        load(processing=False)
        expect(page.locator('#note')).to_contain_text('refused')
        page.set_input_files('#queue',[])
        load(label='ordinary')
        expect(page.locator('#note')).to_contain_text('refused')
        page.set_input_files('#queue',[])
        load()
        expect(page.locator('#review')).to_be_visible()
        page.set_input_files('#files',str(Path('research/lab/review30')/(item+'.wav')))
        page.evaluate("""async()=>{
          const v=document.querySelector('video');
          if(!v.readyState)await new Promise(r=>v.addEventListener('loadedmetadata',r,{once:true}));
          v.currentTime=4.25;await new Promise(r=>v.addEventListener('seeked',r,{once:true}))
        }""")
        page.click('#start')
        expect(page.locator('#a')).to_have_value('4250')
        for k,v in dict(kind='ambiguous',prior='unknown',feasible='no',access='yes').items():
            page.select_option('#'+k,v)
        for k,v in dict(first='3',last='4',speaker='unit',reason='UI test only',b='4000').items():
            page.fill('#'+k,v)
        page.click('[type=submit]')
        expect(page.locator('#note')).to_contain_text('Check your word')
        page.click('#end');page.click('[type=submit]')
        expect(page.locator('#note')).to_contain_text('All items recorded')
        with page.expect_download() as pending:page.click('#download')
        result=corpus.load_labels(pending.value.path())[item]
        lo,hi=result['span']
        assert row['text'].encode()[lo:hi].decode()=='తెలుగు పదం.'
        assert result['onset_ms']==[4250,4250]
        assert not remote and not errors,(remote,errors)
        print('PASS',channel,b.version,'rights and label refusal, playback, timing conflict, UTF-8 span and private JSONL roundtrip')
        b.close()
