from pathlib import Path
import hashlib,zipfile,json,shutil
base=Path("build")
out=base/"release-084"
out.mkdir(exist_ok=True)
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
for src,name in [("NoSpoilSetup.exe","NoSpoilSetup-0.8.4.exe"),("NoSpoil-companion-local.zip","NoSpoil-companion-0.8.4.zip")]:
    shutil.copyfile(base/src,out/name)
    assert digest(out/name)==digest(base/src)
    print(name,digest(out/name))
for name,prefix in [("NoSpoil-sync-local.zip","companion/"),("NoSpoil-companion-local.zip","")]:
    with zipfile.ZipFile(base/name) as archive:
        assert archive.testzip() is None
        manifest=json.loads(archive.read(prefix+"manifest.json"))
        assert manifest['version']==manifest['version_name']=='0.8.4'
        assert ('nativeMessaging' in manifest["permissions"])==bool(prefix)
        for n in ["companion.js","companion.html","languages.js"]:
            assert archive.read(prefix+n)==Path("web" if n=="languages.js" else "web/companion",n).read_bytes()
        if prefix:
            assert archive.read("clock/TeluguSpeech.cs")==Path("tools/TeluguSpeech.cs").read_bytes()
            assert archive.read("clock/model.int8.onnx")==Path("build/model.int8.onnx").read_bytes()
            assert archive.read("clock/NoSpoilClock.exe")==Path("build/NoSpoilClock.exe").read_bytes()
            assert archive.read("clock/OfflineSpeech.cs")==Path("tools/OfflineSpeech.cs").read_bytes()
            assert not any(n.endswith((".wav",".log",".jsonl")) for n in archive.namelist())
print("PASS archives, manifest versions and permissions, source parity, model and host")
