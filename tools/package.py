"""Offline package builder. Does not install, sign or publish."""
from pathlib import Path
import base64,shutil,json,hashlib,zipfile,sys
root=Path('build')
wasm=Path('target/wasm32-unknown-unknown/release/nospoil.wasm').read_bytes()
worker=Path('web/engine.js').read_text().replace('WASM_DATA',base64.b64encode(wasm).decode())
for kind in ('desktop','extension'):
    dst=root/kind
    dst.mkdir(exist_ok=True,parents=True)
    assets=['index.html','style.css','languages.js','landscape.svg','app.js','local.js']
    docs=['LICENSE','README.md','docs/NOTICE.md','docs/sbom.json']
    finder=['companion.html','companion.css','companion.js','platforms.js','align.js']
    contents=assets+finder+['worker-source.js']+[Path(doc).name for doc in docs]
    if kind=='extension':
        contents+=['engine.js','manifest.json','popup.html']
    elif sys.platform=='win32':
        helper=['catalog.py','subtitle_sources.py','speech-packs.json']
        contents+=['nospoil.exe','NoSpoil.cmd','Online lookup.cmd',*helper]
    if dst.is_symlink() or any((dst/name).is_symlink() for name in contents):
        raise RuntimeError('Use a plain build folder')
    for f in finder:shutil.copyfile(Path('web/companion')/f,dst/f)
    for f in assets:shutil.copyfile(Path('web')/f,dst/f)
    if kind=='desktop':
        (dst/'worker-source.js').write_text('const workerCode='+json.dumps(worker)+';\nconst dialogueWorkerCode='+json.dumps(Path('web/languages.js').read_text('utf8'))+';')
        if sys.platform=='win32':
            for f in helper:shutil.copyfile(Path('tools')/f,dst/f)
            (dst/'Online lookup.cmd').write_text('@echo off\nsetlocal\npython -I -B "%~dp0catalog.py"\nif errorlevel 1 pause\n')
            shutil.copyfile('target/release/nospoil.exe',dst/'nospoil.exe')
            (dst/'NoSpoil.cmd').write_text('@echo off\nsetlocal\nset "edge=%ProgramFiles(x86)%\\Microsoft\\Edge\\Application\\msedge.exe"\nif exist "%edge%" (\n start "" "%edge%" --app="file:///%~dp0index.html"\n) else (\n start "" "%~dp0index.html"\n)\n')
    else:
        (dst/'worker-source.js').write_text('// Worker is bundled as engine.js')
        (dst/'engine.js').write_text(worker)
        (dst/'manifest.json').write_text(json.dumps(dict(manifest_version=3,name='NoSpoil Local',version='0.8.1',description='Open a private caption workspace. No access to the current website.',action=dict(default_popup='popup.html'),content_security_policy=dict(extension_pages="script-src 'self' 'wasm-unsafe-eval'; object-src 'none'")),indent=2))
        (dst/'popup.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>NoSpoil</title><link rel="stylesheet" href="style.css"><body><section class="panel"><h2>NoSpoil</h2><p>Site integration unavailable. No page access requested.</p><a target="_blank" rel="noopener" href="index.html">Open local files</a></section></body></html>')
    for x in docs:shutil.copyfile('docs/offline/README.md' if x=='README.md' else x,dst/Path(x).name)
    path=root/f'NoSpoil-{kind}-0.8.1.zip'
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for name in sorted(contents,key=str.lower):
            z.writestr(zipfile.ZipInfo(name),(dst/name).read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
    print(path,hashlib.sha256(path.read_bytes()).hexdigest())

if sys.platform=='win32':
    path=root/'NoSpoil-jobs-0.8.2.zip'
    files=['docs/companion.md','tools/indic.py','tools/speech-packs.json','tools/film_draft.py','tools/streaming.py','tools/register_helper.py','tools/subtitle_sources.py','tools/workbench.py','tools/detect.py','tools/jobs.py','tools/pack_manager.py','tools/draft.py','tools/multilingual.py',
           'tools/correct.py','target/release/nospoil.exe','README.md','LICENSE',
           'docs/NOTICE.md','docs/sbom.json','research/model-card.md']
    with zipfile.ZipFile(path,'w') as z:
        for f in sorted(map(Path,files)):
            if f==Path('README.md'):f=Path('docs/offline/README.md')
            data=f.read_bytes()
            if f==Path('docs/offline/README.md'):
                data=Path('docs/offline/jobs-082.md').read_bytes()+b'\n'+data
            z.writestr(zipfile.ZipInfo(f.name),data,compress_type=zipfile.ZIP_DEFLATED)
    print(path,hashlib.sha256(path.read_bytes()).hexdigest())



# Separate opt-in extension. The zero-permission offline extension is unchanged.
connected=root/'companion'
connected.mkdir(exist_ok=True,parents=True)
addon=['manifest.json','open.js','companion.html','companion.css','companion.js','platforms.js','align.js']
shared=['index.html','style.css','languages.js','landscape.svg','app.js','local.js','engine.js','worker-source.js','LICENSE','README.md','NOTICE.md','sbom.json']
archive=root/'NoSpoil-companion-0.8.1.zip'
with zipfile.ZipFile(archive,'w') as z:
    z.writestr(zipfile.ZipInfo('companion.md'),Path('docs/companion.md').read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
    for name in sorted(addon+shared):
        src=(Path('web/companion') if name in addon else root/'extension')/name
        dst=connected/name
        if connected.is_symlink() or dst.is_symlink():raise RuntimeError('Use a plain build folder')
        shutil.copyfile(src,dst)
        z.writestr(zipfile.ZipInfo(name),dst.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
print(archive,hashlib.sha256(archive.read_bytes()).hexdigest())
