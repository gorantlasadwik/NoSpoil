"""Exercise the real local resolver and package manifest. No simulated Kodi APIs."""
from pathlib import Path
import xml.etree.ElementTree as ET
import tempfile,zipfile,hashlib,runpy,os
root=Path('adapters/kodi/service.subtitles.nospoil')
addon=ET.parse(root/'addon.xml').getroot()
assert addon.attrib['id']==root.name
library=addon.find("extension[@point='xbmc.subtitle.module']").attrib['library']
assert library=='service.py'
out=Path('build/adapters')/(root.name+'-'+addon.attrib['version']+'.zip')
out.parent.mkdir(exist_ok=True,parents=True)
with zipfile.ZipFile(out,'w') as z:
    for f in ('addon.xml',library,'LICENSE'):
        data=(Path(f) if f=='LICENSE' else root/f).read_bytes()
        z.writestr(zipfile.ZipInfo(root.name+'/'+f),data,compress_type=zipfile.ZIP_DEFLATED)
with tempfile.TemporaryDirectory() as d,zipfile.ZipFile(out) as z:
    assert z.testzip() is None and len(z.namelist())==3
    z.extractall(d)
    resolve=runpy.run_path(str(Path(d)/root.name/library))['resolve']
    movie=Path(d)/'సాక్షి.mp4'
    side=movie.with_suffix('.nospoil.en.srt')
    search={'action':['search']}
    assert not resolve(str(movie),search)
    movie.write_bytes(b'1'*200000)
    assert not resolve(str(movie),search)
    side.write_bytes(Path('fixtures/expected.srt').read_bytes())
    for path in ('','film.mp4','https://example.invalid/title','smb://library/film','//remote/share/film.mp4'):
        assert resolve(path,search) is None
    kind,key=resolve(str(movie),search)
    assert kind=='list' and resolve(str(movie),{'action':['manualsearch']})==(kind,key)
    download={'action':['download'],'id':[key]}
    assert resolve(str(movie),download)==('file',str(side))
    for bad in ([key,key],['other'],[]):assert not resolve(str(movie),dict(download,id=bad))
    t=movie.stat()
    with movie.open('r+b') as stream:
        stream.seek(100000);stream.write(b'2')
    os.utime(movie,ns=(t.st_atime_ns,t.st_mtime_ns))
    assert not resolve(str(movie),download)
    download['id']=[resolve(str(movie),search)[1]]
    side.write_bytes(Path('fixtures/witness.srt').read_bytes())
    assert not resolve(str(movie),download)
    for data in (b'',b'bad',b'-->\x00',b'-->\xff',b'-->'+b'0'*8388608):
        side.write_bytes(data)
        assert resolve(str(movie),search) is None
print('PASS local resolver, XML, archive, UTF-8 paths, identical-size edition swap, invalid sidecars, stale selection')
print(out.name,hashlib.sha256(out.read_bytes()).hexdigest(),'archive check only, see separate host test')
