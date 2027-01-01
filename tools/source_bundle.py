"""Build the source archive from a clean release tree."""
from pathlib import Path
import zipfile,hashlib,sys
out=Path('build/NoSpoil-source-and-evidence.zip')
files=[Path(p) for p in ['.cargo/config.toml','.gitattributes','.gitignore','Cargo.lock','Cargo.toml','README.md','CHECKLIST.md','STATUS.md','LICENSE','CONTRIBUTING.md','CHANGELOG.md','SECURITY.md']]
for root in ['.github','src','tests','tools','docs','examples','adapters','fixtures','evidence','web','research']:
    if root=='research':
        found=[*Path(root).glob('*'),*Path(root,'blood').glob('*')]
    else:found=Path(root).rglob('*')
    for f in found:
        if not f.is_file() or '__pycache__' in f.parts or f.name in ('harden.py',):continue
        if f.is_symlink() or f.suffix.lower() in ('.exe','.dll','.zip','.gz','.bin','.wav','.mp4','.pyd','.pyc','.part') or f.stat().st_size>3*1024**2:raise RuntimeError(str(f))
        files.append(f)
with zipfile.ZipFile(out,'w') as z:
    for f in sorted(files):
        data=f.read_bytes()
        if str(Path.home()).encode() in data:raise ValueError(f)
        z.writestr(zipfile.ZipInfo(f.as_posix()),data,compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None and not any('research/lab/' in f for f in z.namelist())
    print(len(z.namelist()),'source and evidence entries')
Path('build/SHA256SUMS.txt').write_text(''.join(hashlib.sha256(f.read_bytes()).hexdigest()+'  '+f.name+'\n' for f in sorted([out, *(out.parent/('NoSpoil-'+name+'-0.8.1.zip') for name in ('extension','desktop','companion')),out.parent/'NoSpoil-jobs-0.8.1.zip'])))
