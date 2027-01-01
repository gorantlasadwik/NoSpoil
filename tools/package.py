"""Offline package builder. Does not install, sign or publish."""
from pathlib import Path
import base64,shutil,json,hashlib,zipfile,sys
root=Path('build')
wasm=Path('target/wasm32-unknown-unknown/release/nospoil.wasm').read_bytes()
worker=Path('web/engine.js').read_text().replace('WASM_DATA',base64.b64encode(wasm).decode())
for kind in ('desktop','extension'):
    dst=root/kind
    dst.mkdir(exist_ok=True,parents=True)
    for f in ['index.html','style.css','landscape.svg','app.js','local.js']:shutil.copyfile(Path('web')/f,dst/f)
    if kind=='desktop':
        (dst/'worker-source.js').write_text('const workerCode='+json.dumps(worker)+';')
        if sys.platform=='win32':
            shutil.copyfile('target/release/nospoil.exe',dst/'nospoil.exe')
            (dst/'NoSpoil.cmd').write_text('@echo off\nsetlocal\nset "edge=%ProgramFiles(x86)%\\Microsoft\\Edge\\Application\\msedge.exe"\nif exist "%edge%" (\n start "" "%edge%" --app="file:///%~dp0index.html"\n) else (\n start "" "%~dp0index.html"\n)\n')
    else:
        (dst/'worker-source.js').write_text('// Worker is bundled as engine.js')
        (dst/'engine.js').write_text(worker)
        (dst/'manifest.json').write_text(json.dumps(dict(manifest_version=3,name='NoSpoil Local',version='0.1.0',description='Open a private caption workspace. No access to the current website.',action=dict(default_popup='popup.html'),content_security_policy=dict(extension_pages="script-src 'self' 'wasm-unsafe-eval'; object-src 'none'")),indent=2))
        (dst/'popup.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>NoSpoil</title><link rel="stylesheet" href="style.css"><body><section class="panel"><h2>NoSpoil</h2><p>Site integration unavailable. No page access requested.</p><a target="_blank" rel="noopener" href="index.html">Open local files</a></section></body></html>')
    for x in ['LICENSE','README.md','docs/NOTICE.md','docs/sbom.json']:
        if Path(x).exists():shutil.copyfile(x,dst/Path(x).name)
    path=root/f'NoSpoil-{kind}-0.1-alpha.zip'
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for f in sorted(dst.iterdir()):
            info=zipfile.ZipInfo(f.name)
            z.writestr(info,f.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
    print(path,hashlib.sha256(path.read_bytes()).hexdigest())

