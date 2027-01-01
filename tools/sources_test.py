"""Anonymous, opt-in public controls. Retain aggregate data only."""
from subtitle_sources import *
import tempfile,subprocess,io
def offline():
    for url in ['http://archive.org','https://example.invalid','https://archive.org.example.invalid','https://archive.org@other.invalid']:
        assert not allowed(url,'archive.org')
    for msg in [{},dict(source='archive',url='file'),dict(operation='run',source='archive',title='A',language='en',rights=True)]:
        data=json.dumps(msg).encode()
        reader=io.BytesIO(struct.pack('<I',len(data))+data)
        writer=io.BytesIO()
        framed(reader,writer)
        packet=writer.getvalue()
        assert len(packet)==4+struct.unpack('<I',packet[:4])[0] and json.loads(packet[4:])['error']
    from register_helper import config
    eid='a'*32
    origin='chrome-extension://'+eid+'/'
    for name in ['chrome','edge']:
        manifest=config(Path.cwd(),name,eid)
        assert manifest['allowed_origins']==[origin] and manifest['type']=='stdio'
        for invalid in ['*','file:///','a'*31,'x'*32]:
            try:config(Path.cwd(),name,invalid)
            except ValueError:pass
            else:raise AssertionError('invalid extension')
    data=json.dumps(dict(operation='search',source='opensubtitles',title='Test',language='te',rights=True)).encode()
    env=dict(os.environ,OPENSUBTITLES_API_KEY='')
    r=subprocess.run([sys.executable,'-I',str(Path(__file__).with_name('subtitle_sources.py')),origin],
       env=env,input=struct.pack('<I',len(data))+data,capture_output=True,check=True)
    assert json.loads(r.stdout[4:])=={'error':'api_key_required'}
    msg=dict(operation='search',source='subsource',title='Test',language='te',rights=True)
    data=json.dumps(msg).encode()
    r=subprocess.run([sys.executable,'-I',str(Path(__file__).with_name('subtitle_sources.py')),origin],
       env=dict(env,SUBSOURCE_API_KEY=''),input=struct.pack('<I',len(data))+data,capture_output=True,check=True)
    assert json.loads(r.stdout[4:])=={'error':'subsource_key_required'}
    import zipfile
    for n in (1,2):
        b=io.BytesIO()
        with zipfile.ZipFile(b,'w') as z:
            for i in range(n):z.writestr(f'part{i}.srt',Path('fixtures/witness.srt').read_bytes())
        if n==1:assert single_srt(b.getvalue()).encode()==Path('fixtures/witness.srt').read_bytes()
        else:
            try:single_srt(b.getvalue())
            except Refusal:pass
            else:raise AssertionError('ambiguous multi-file result')
    print('PASS SubSource no-key refusal, in-memory SRT and ambiguous archive rejection')
    print('PASS declined unconfirmed, unexpected URL and operation, framed responses')
    print('PASS single-ID native manifest plan and isolated subprocess missing-key refusal')
def live():
    with tempfile.TemporaryDirectory() as d:
        for source,q in [('commons','Big Buck Bunny'),('archive','Inane Debates')]:
            msg=dict(operation='search',language='en',source=source,title=q,rights=True)
            result=handle(msg)
            print(source,len(result['choices']),'choices',flush=True)
            selected=result['choices'][0]
            r=handle(dict(msg,operation='read',id=selected['id']))
            with (Path(d)/(source+'.srt')).open('xb') as f:f.write(r['track'].encode())
            out=subprocess.run(['target/release/nospoil.exe','inspect',str(Path(f.name))],capture_output=True)
            assert out.returncode==0,(source,out.stderr[:100])
            print('PASS',source,selected['page'],json.loads(out.stdout.splitlines()[-1])['cues'],'cues through Rust, temporary file only')
if __name__=='__main__':
    offline()
    if '--live' in sys.argv:live()
