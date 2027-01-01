from pathlib import Path
from tempfile import TemporaryDirectory
import pack_manager as pm
import json
with TemporaryDirectory() as d:
    root=Path(d)
    for lang in ['en','te']:
        src=Path('research/lab')
        assert pm.install(root,lang,src)=='installed'
        before=pm.inspect(root,lang)
        assert before['installed']
        print(json.dumps(before))
        assert pm.install(root,lang,src)=='already_verified'
        damaged=root/pm.PACKS[lang][0]
        damaged.write_bytes(b'broken')
        try:pm.install(root,lang,root)
        except ValueError as e:assert str(e)=='invalid_pack'
        else:raise AssertionError('invalid accepted')
        assert pm.inspect(root,lang)==before
        extra=pm.destination(root,lang)/'unmanaged'
        extra.write_bytes(b'do not remove')
        try:pm.remove(root,lang)
        except ValueError as e:assert str(e)=='unmanaged_files'
        else:raise AssertionError('unmanaged deletion')
        assert extra.read_bytes()==b'do not remove'
        extra.unlink()
        assert pm.remove(root,lang)=='removed'
        assert not pm.inspect(root,lang)['installed']
        print(json.dumps(dict(language=lang,corrupt_update='refused',removal='passed')))
