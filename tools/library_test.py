"""Exercise actual sidecar writes in a disposable two-cut local library."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess,sys,hashlib
exe=Path('target/release/nospoil.exe')
def call(*args,ok=True):
    r=subprocess.run(args,capture_output=True)
    assert (r.returncode==0)==ok,(r.returncode,r.stderr)
    assert b'Traceback' not in r.stderr
def digest(file):
    return hashlib.sha256(file.read_bytes()).digest()
with TemporaryDirectory() as d:
    root=Path(d)
    outputs=set()
    protected={}
    for edition in ('short','long'):
        video=root/('Movie - '+edition+'.mp4')
        video.write_bytes(Path('research/lab/demo.mp4').read_bytes())
        protected[video]=digest(video)
        for lang in ('en','te'):
            project=root/(edition+'-'+lang+'.json')
            source=project.with_suffix('.srt')
            bits=Path('fixtures/witness.srt').read_bytes()
            if lang=='te':
                bits=bits.replace(b'The only witness was my sister.','ఒక్కరే సాక్షి నా సోదరి.'.encode())
                assert 'సోదరి'.encode() in bits
            source.write_bytes(bits)
            call(exe,'project',source,project,video.stem,lang,*(['1:4:15100000'] if lang=='en' else []))
            protected[source]=digest(source)
            protected[project]=digest(project)
            for host in ('jellyfin','plex'):
                dest=video.with_name(video.stem+('.NoSpoil' if host=='jellyfin' else '')+'.'+lang+'.srt')
                args=[sys.executable,'adapters/library.py',host,video,lang,source,project]
                call(*args)
                assert not dest.exists()
                call(*args,'--write')
                assert dest.read_bytes()==(Path('fixtures/expected.srt').read_bytes() if lang=='en' else bits)
                outputs.add(dest)
                dest.write_bytes(b'pre-existing library track')
                call(*args,'--write',ok=False)
                assert dest.read_bytes()==b'pre-existing library track'
                print('PASS',edition,lang,host,'plan, export, collision')
    assert len(outputs)==8 and all(digest(p)==v for p,v in protected.items())
    other=root/'another.mp4'
    other.write_bytes(video.read_bytes())
    for media,language in ((other,'te'),(video,'en')):
        r=subprocess.run([sys.executable,'adapters/library.py','plex',media,language,source,project,'--write'],capture_output=True)
        assert r.returncode and b'Check edition and language' in r.stderr
    assert not (root/'another.te.srt').exists()
    print('PASS edition and language mismatch, all input hashes unchanged')
