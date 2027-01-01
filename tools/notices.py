"""Build locked SPDX-style inventory and ship actual licence texts."""
import json,hashlib,tomllib,subprocess,tarfile,io
from pathlib import Path
meta=json.loads(subprocess.check_output(['cargo','metadata','--offline','--locked','--format-version','1']))
lock=tomllib.loads(Path('Cargo.lock').read_text())['package']
packages=[]
def license_texts(manifest,item):
    # A Cargo source cache can omit non-build files. Use the locked crate
    # directly without extracting its contents or trusting an unversioned folder.
    src=Path(manifest).parent
    base=item['name']+'-'+item['version']
    archive=src.parents[2]/'cache'/src.parent.name/(base+'.crate')
    if archive.is_file():
        data=archive.read_bytes()
        if hashlib.sha256(data).hexdigest()!=item['checksum']:
            raise ValueError('crate checksum mismatch: '+base)
        with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as t:
            return sorted((Path(m.name).name,t.extractfile(m).read().decode('utf8'))
                          for m in t if m.isfile() and Path(m.name).parent==Path(base)
                          and Path(m.name).name.startswith(('LICENSE','COPYING')))
    # A vendored Cargo source can be used offline without a registry cache.
    checksum=json.loads((src/'.cargo-checksum.json').read_bytes())
    if checksum['package']!=item['checksum']:
        raise ValueError('vendor revision mismatch: '+base)
    texts=[]
    for name,digest in sorted(checksum['files'].items()):
        if not name.startswith(('LICENSE','COPYING')) or Path(name).name!=name:continue
        data=(src/name).read_bytes()
        if hashlib.sha256(data).hexdigest()!=digest:raise ValueError(name)
        texts.append((name,data.decode('utf8')))
    return texts
lines=['# Third-party notices','','This build uses the following Rust crates from Cargo.lock, including build and target-specific dependencies. No ASR weights, research packages, browsers or multimedia frameworks are included.']
for x in sorted(meta['packages'],key=lambda x:x['name']):
    if x['name']=='nospoil':continue
    item=next(k for k in lock if k['name']==x['name'] and k['version']==x['version'])
    packages.append(dict(name=x['name'],version=x['version'],license=x['license'],url=x['repository'],registry=item['source'],sha256=item['checksum'],purl='pkg:cargo/'+x['name']+'@'+x['version']))
    lines.extend(['','## '+x['name']+' '+x['version'],'',x['license'] or 'Unresolved','',x['repository'] or ''])
    files=license_texts(x['manifest_path'],item)
    if not files or not x['license']:raise ValueError(x['name'])
    for name,body in sorted(files,key=lambda f:(f[0].startswith('COPYING'),f[0])):
        lines.extend(['','### '+name,'','```',body.replace('\r\n','\n').rstrip(),'```'])
Path('docs/sbom.json').write_text(json.dumps(dict(product='nospoil',version='0.3.0-dev.1',dependencies=packages),indent=2))
Path('docs/NOTICE.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
print(len(packages),'locked crates')

