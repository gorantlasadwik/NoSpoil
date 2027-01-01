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
    check('node','tests/context08.mjs')
    check('node','tests/dialogue.mjs')
    check('node','tests/challenge07.mjs')
    check('node','tests/guardrails07.mjs')
    check('node','tests/eval07.mjs')
    check('node','tests/answer07.mjs')
    check(sys.executable,'tools/streaming_test.py')
    check(sys.executable,'tools/phrase_stream_test.py')
    check(sys.executable,'research/precision.py')
    check(sys.executable,'research/challenge.py')
    check(sys.executable,'tools/kodi_check.py')
    check(sys.executable,'tools/sources_test.py')
    kodi=Path('build/adapters/service.subtitles.nospoil-0.1.0.zip')
    assert kodi.read_bytes()==(root/kodi).read_bytes()
    print('PASS byte-identical local Kodi test package',flush=True)
    check(str(root/'target/release/nospoil.exe'),'export','fixtures/witness.srt','fixtures/golden.json','build/out.srt')
    assert (root/'build/out.srt').read_bytes()==Path('fixtures/expected.srt').read_bytes()
    print('PASS isolated golden byte comparison')
    for p in sorted(Path('build')/line.split()[1] for line in Path('build/SHA256SUMS.txt').read_text().splitlines() if '-source-' not in line):
        with ZipFile(p) as installed,ZipFile(root/p) as rebuilt:
            assert 'private-test.txt' not in rebuilt.namelist()
            assert installed.namelist()==rebuilt.namelist()
            diff=[f for f in installed.namelist() if installed.read(f)!=rebuilt.read(f)]
            print(p.name,'different files',diff)
            assert not diff,'content changed after rebuilding'
            assert p.read_bytes()==(root/p).read_bytes(),'archive bytes changed'
            print('PASS byte-identical archive',p.name,flush=True)
