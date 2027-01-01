"""Build locked SPDX-style inventory and ship actual licence texts."""
import json,hashlib,tomllib,subprocess
from pathlib import Path
meta=json.loads(subprocess.check_output(['cargo','metadata','--offline','--locked','--format-version','1']))
lock=tomllib.loads(Path('Cargo.lock').read_text())['package']
packages=[]
lines=['# Third-party notices','','This build uses the following Rust crates from Cargo.lock, including build and target-specific dependencies. No ASR weights, research packages, browsers or multimedia frameworks are included.']
for x in sorted(meta['packages'],key=lambda x:x['name']):
    if x['name']=='nospoil':continue
    item=next(k for k in lock if k['name']==x['name'] and k['version']==x['version'])
    d=Path('research/lab/vendor')/x['name'] if (Path('research/lab/vendor')/x['name']).is_dir() else Path(x['manifest_path']).parent
    packages.append(dict(name=x['name'],version=x['version'],license=x['license'],url=x['repository'],registry=item['source'],sha256=item['checksum'],purl='pkg:cargo/'+x['name']+'@'+x['version']))
    lines.extend(['','## '+x['name']+' '+x['version'],'',x['license'] or 'Unresolved','',x['repository'] or ''])
    files=sorted(d.glob('LICENSE*'))+sorted(d.glob('COPYING*'))
    if not files or not x['license']:raise ValueError(x['name'])
    for f in files:
        lines.extend(['','### '+f.name,'','```',f.read_text('utf8').rstrip(),'```'])
Path('docs/sbom.json').write_text(json.dumps(dict(product='nospoil',version='0.1.0-alpha.1',dependencies=packages),indent=2))
Path('docs/NOTICE.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
print(len(packages),'locked crates')

