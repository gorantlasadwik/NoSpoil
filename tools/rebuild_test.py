"""Rebuild our validated source in an empty temp directory using only cached crates."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from subprocess import run
import os,sys
assert sys.platform=='win32'
with TemporaryDirectory() as temp:
    root=Path(temp)
    with ZipFile('build/NoSpoil-source-and-evidence.zip') as z:
        for member in z.namelist():
            p=Path(member)
            assert not p.is_absolute() and '..' not in p.parts
            assert z.read(member)==p.read_bytes(),member
        z.extractall(root)
    def check(*args):
        result=run(args,cwd=root,capture_output=True,text=True,env=dict(os.environ,CARGO_TARGET_DIR=str(root/'target')))
        if result.returncode:
            print(result.stderr[-1400:],file=sys.stderr)
            raise RuntimeError(args[1])
        print('PASS',Path(args[0]).name,*args[1:],flush=True)
    check('cargo','test','--offline','--locked')
    check('cargo','build','--offline','--locked','--release')
    check('cargo','build','--offline','--locked','--release','--lib','--target','wasm32-unknown-unknown')
    check(sys.executable,'tools/notices.py')
    for kind in ('desktop','extension'):
        folder=root/'build'/kind
        folder.mkdir(parents=True,exist_ok=True)
        (folder/'private-test.txt').write_text('This unlisted file must stay out of the archive')
    check(sys.executable,'tools/package.py')
    check(sys.executable,'tools/quality_tests.py')
    check('node','tests/adapter.mjs')
    check(str(root/'target/release/nospoil.exe'),'export','fixtures/witness.srt','fixtures/golden.json','build/out.srt')
    assert (root/'build/out.srt').read_bytes()==Path('fixtures/expected.srt').read_bytes()
    print('PASS isolated golden byte comparison')
    for p in sorted(Path('build').glob('NoSpoil-*-0.3.0-dev.1.zip')):
        with ZipFile(p) as installed,ZipFile(root/p) as rebuilt:
            assert 'private-test.txt' not in rebuilt.namelist()
            assert installed.namelist()==rebuilt.namelist()
            diff=[f for f in installed.namelist() if installed.read(f)!=rebuilt.read(f)]
            print(p.name,'different files',diff)
            assert not diff,'content changed after rebuilding'
            assert p.read_bytes()==(root/p).read_bytes(),'archive bytes changed'
            print('PASS byte-identical archive',p.name,flush=True)
