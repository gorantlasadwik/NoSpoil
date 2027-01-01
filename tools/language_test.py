"""Catalogue coherence and local model routing. No model downloads."""
from pathlib import Path
import re,tempfile
import pack_manager as pm
from multilingual import script
from tinyasr import Model
lab=Path("research/lab")
codes=set(pm.CATALOG["names"])
assert len(codes)==73 and set(pm.PACKS)==codes|{'vad'}
assert {token for f in pm.CATALOG['files'] for token in f.split('.')[0].split('-')}==codes
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    for code in codes:
        f,d=pm.PACKS[code]
        size,sha=pm.CATALOG["files"][f]
        assert sha==d and re.fullmatch('[0-9a-f]{64}',d) and 0<size<=40000000
        assert code in f.split('.')[0].split('-') and not pm.inspect(root,code)['installed']
    for code in ['xx','mixed','hi/../ru']:
        try:pm.inspect(root,code)
        except ValueError:pass
        else:raise AssertionError(code)
    print('PASS',len(codes),'catalogue routes and missing/unsupported packs')
    for first,source in [('te',lab),('en',lab),('hi',pm.destination(lab/'pack05','hi'))]:
        model=Model(pm.pack(source,first),vad=pm.pack(source,'vad'),offline=True,threads=1)
        expected=set(pm.PACKS[first][0].split('.')[0].split('-'))
        assert expected<=set(model.languages), model.languages
        for code in sorted(expected):
            assert code in model.languages
            assert pm.install(root,code,source)=='installed'
            assert pm.inspect(root,code)['installed']
            assert pm.remove(root,code)=='removed'
        print('PASS verified model languages, install and remove',sorted(expected))
for word,tag in [('తెలుగు','te'),('తెలుగుhello','mixed'),('संवाद','devanagari'),('தமிழ்','tamil'),('کون','arabic'),('世界','han'),('Привет','cyrillic')]:
    assert script(word)==tag,(word,script(word))
print('PASS seven script controls')
