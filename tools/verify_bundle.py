"""Local release checks. Does not infer product qualification from package integrity."""
from pathlib import Path
import hashlib,json,zipfile,base64
root=Path('build')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sums={name:digest for digest,name in (line.split() for line in (root/'SHA256SUMS.txt').read_text().splitlines())}
assert set(sums)=={'NoSpoil-source-and-evidence.zip',*(
    f'NoSpoil-{kind}-0.8.1.zip' for kind in ('desktop','extension','companion')),'NoSpoil-jobs-0.8.2.zip'}
deb=root/'nospoil-cli_0.8.0_amd64.deb'
if deb.exists():
    expected,filename=deb.with_suffix('.sha256').read_text().split()
    assert filename==deb.name and expected==sha(deb)
    assert expected in Path('evidence/debian-08.txt').read_text()
    print('PASS',deb.name,expected)
for name,digest in sums.items():
    path=root/name
    assert sha(path)==digest
    with zipfile.ZipFile(path) as z:
        files=z.namelist()
        assert z.testzip() is None and len(files)==len(set(files))
        assert all(not (Path(f).is_absolute() or '..' in Path(f).parts) for f in files)
        assert 'research/lab' not in ' '.join(files)
        if 'source' in name:
            for file in files:
                assert z.read(file)==Path(file).read_bytes(),file
            assert {'tools/phrase_stream_test.py','research/phrase_endurance.py','evidence/release-082.json','tools/release082.py','evidence/release-081.json','tools/opening_test.py','research/number081.py','tools/release081.py','evidence/release-08.json','evidence/clock-08.jsonl','evidence/mixed-08.jsonl','evidence/pipe-08.json','evidence/paced-08.jsonl','tools/release08.py','tools/pipe_test.py','tests/context08.mjs','research/paced08.py','research/mixed08.py','tools/evidence_index.py','docs/EVIDENCE.md','evidence/plex-07.txt','tools/plex_test.py','tools/plex_observer.py','evidence/release-07.json','evidence/endurance-07.json','evidence/continuous-07.jsonl',
                    'evidence/slow-07.jsonl','tools/release07.py','tools/endurance_summary.py','evidence/caption-matrix-07.json',
                    'tests/guardrails07.mjs','evidence/indic-validation-07.json','STATUS.md','CHECKLIST.md','tools/indic.py','tools/release_checks.py','evidence/release-06.json','evidence/debian-06.txt','web/languages.js','evidence/indic-final.json','tests/dialogue.mjs','docs/contracts.md','docs/acceptance.md',
                    'evidence/SUMMARY.md','tools/verify_bundle.py','tools/rebuild_test.py',
                    'tools/workbench.py','tools/package.py','research/run30.py',
                    'research/second_pass.py','research/transfer.py','tools/multilingual.py','tools/phrase_tests.py',
                    'evidence/switch-transfer.json','evidence/draft-check.json','evidence/selective.json',
                    'evidence/precision-revised.json','tools/kodi_check.py'}<=set(files)
        elif '-companion-' in name:
            manifest=json.loads(z.read('manifest.json'))
            assert manifest['permissions']==['activeTab','scripting'] and manifest['optional_permissions']==['nativeMessaging']
            assert manifest['optional_host_permissions']==['https://*.archive.org/*', 'https://images-assets.nasa.gov/*', 'https://durian.blender.org/*', 'https://download.blender.org/*']
            assert not set(manifest)&{'host_permissions','content_scripts','externally_connectable'}
            assert len(files)==18 and digest in Path('evidence/packages-081.txt').read_text()
            for f in files:
                src=Path('docs/companion.md') if f=='companion.md' else Path('web/companion')/f
                assert z.read(f)==(src if src.is_file() else root/'extension'/f).read_bytes()
        elif '-jobs-' in name:
            for f in ['docs/companion.md','tools/indic.py','tools/speech-packs.json','tools/film_draft.py','tools/streaming.py','tools/register_helper.py','tools/subtitle_sources.py','tools/workbench.py','tools/detect.py','tools/jobs.py','tools/pack_manager.py','tools/draft.py','tools/multilingual.py',
                      'tools/correct.py','target/release/nospoil.exe','README.md','LICENSE',
                      'docs/NOTICE.md','docs/sbom.json','research/model-card.md']:
                expected=(Path('docs/offline/jobs-082.md').read_bytes()+b'\n'+Path('docs/offline/README.md').read_bytes() if f=='README.md' else Path(f).read_bytes())
                assert z.read(Path(f).name)==expected
            assert len(files)==20 and digest in Path('evidence/packages-082.txt').read_text()
        else:
            assets={'languages.js','app.js','local.js','index.html','landscape.svg','style.css'}
            extras={'nospoil.exe','NoSpoil.cmd','Online lookup.cmd','catalog.py','subtitle_sources.py','speech-packs.json'} if 'desktop' in name else {'manifest.json','popup.html','engine.js'}
            finder={'companion.html','companion.js','companion.css','platforms.js'}
            for f in finder:assert z.read(f)==(Path('web/companion')/f).read_bytes()
            assert set(files)==assets|extras|finder|{'README.md','LICENSE','sbom.json','NOTICE.md','worker-source.js'}
            for file in assets:
                assert z.read(file)==(Path('web')/file).read_bytes()
            for file in ('README.md','LICENSE','docs/NOTICE.md','docs/sbom.json'):
                assert z.read(Path(file).name)==Path('docs/offline/README.md' if file=='README.md' else file).read_bytes()
            encoded=base64.b64encode(Path('target/wasm32-unknown-unknown/release/nospoil.wasm').read_bytes())
            if 'desktop' in name:
                for f in ['catalog.py','subtitle_sources.py','speech-packs.json']:assert z.read(f)==(Path('tools')/f).read_bytes()
                assert z.read('nospoil.exe')==Path('target/release/nospoil.exe').read_bytes()
                assert digest in Path('evidence/packages-081.txt').read_text()
                assert encoded in z.read('worker-source.js')
            else:
                assert encoded in z.read('engine.js')
                assert not set(json.loads(z.read('manifest.json')))&{'permissions','background','content_scripts','host_permissions','optional_permissions','optional_host_permissions'}
            assert digest in Path('evidence/packages-081.txt').read_text()
        print('PASS',name,'entries',len(files),digest)
