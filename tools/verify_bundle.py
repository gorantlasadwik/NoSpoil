"""Local release checks. Does not infer product qualification from package integrity."""
from pathlib import Path
import hashlib,json,zipfile,base64
root=Path('build')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sums={name:digest for digest,name in (line.split() for line in (root/'SHA256SUMS.txt').read_text().splitlines())}
assert len(sums)==3
for name,digest in sums.items():
    path=root/name
    assert sha(path)==digest
    with zipfile.ZipFile(path) as z:
        files=z.namelist()
        assert z.testzip() is None and len(files)==len(set(files))
        assert all(not (Path(f).is_absolute() or '..' in Path(f).parts) for f in files)
        assert 'research/lab' not in ' '.join(files)
        if 'source' in name:
            for file in files:
                assert z.read(file)==Path(file).read_bytes(),file
            assert {'STATUS.md','CHECKLIST.md','docs/contracts.md','evidence/SUMMARY.md','tools/verify_bundle.py','research/second_pass.py'}<=set(files)
        else:
            for file in ('app.js','local.js','index.html','landscape.svg','style.css'):
                assert z.read(file)==(Path('web')/file).read_bytes()
            encoded=base64.b64encode(Path('target/wasm32-unknown-unknown/release/nospoil.wasm').read_bytes())
            if 'desktop' in name:
                assert z.read('nospoil.exe')==Path('target/release/nospoil.exe').read_bytes()
                assert digest in Path('evidence/public-packages.txt').read_text()
                assert encoded in z.read('worker-source.js')
            else:
                assert encoded in z.read('engine.js')
                assert not set(json.loads(z.read('manifest.json')))&{'permissions','background','content_scripts','host_permissions'}
            assert digest in Path('evidence/public-packages.txt').read_text()
        print('PASS',name,'entries',len(files),digest)
