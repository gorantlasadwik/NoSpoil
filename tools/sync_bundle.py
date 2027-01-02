"""Package local sync builds without changing the published release or a browser profile."""
from pathlib import Path
import hashlib,zipfile,json,base64
build=Path("build")
bundle=build/"NoSpoil-sync-local.zip"
files={"SETUP.md":Path("docs/clock.md").read_bytes(),
       "NoSpoil-embed-local.pyz":(build/"NoSpoil-embed-local.pyz").read_bytes()}
for folder in ("companion","clock"):
    with zipfile.ZipFile(build/f"NoSpoil-{folder}-local.zip") as source:
        for n in source.namelist():
            assert Path(n).name==n and ":" not in n
            files[folder+"/"+n]=source.read(n)
files["clock/clock.md"]=files["SETUP.md"]
files["youtube-session.md"]=Path("docs/youtube-session.md").read_bytes()
from sync_speech import payload
for asset,content in payload(build):
    files["clock/"+asset]=content
# Dedicated native edition. The ordinary Companion keeps this permission optional.
manifest=json.loads(files["companion/manifest.json"])
manifest["optional_permissions"].remove("nativeMessaging")
if not manifest["optional_permissions"]: del manifest["optional_permissions"]
manifest["permissions"].append("nativeMessaging")
manifest["name"]="NoSpoil Companion · Windows Sync"
manifest["key"]=Path("tools/clock_public_key.txt").read_text("ascii").strip()
public_id=hashlib.sha256(base64.b64decode(manifest["key"],validate=True)).hexdigest()[:32].translate(str.maketrans("0123456789abcdef","abcdefghijklmnop"))
assert 'const string Id="'+public_id+'";' in Path("tools/ClockSetup.cs").read_text("utf8")
files["companion/manifest.json"]=json.dumps(manifest,indent=2).encode()
for n in ("companion.js","companion.html","companion.css","align.js","open.js","platforms.js"):
    assert files["companion/"+n]==Path("web/companion",n).read_bytes()
assert files["clock/NoSpoilClock.exe"]==(build/"NoSpoilClock.exe").read_bytes()
assert files["clock/NoSpoilClock.cs"]==Path("tools/NoSpoilClock.cs").read_bytes()
assert files["clock/ControlClock.cs"]==Path("tools/ControlClock.cs").read_bytes()
with zipfile.ZipFile(build/"NoSpoil-embed-local.pyz") as embed:
    assert embed.read("align.js")==files["companion/align.js"]
    for n in ("index.html","clock.js","viewer.js"):
        assert embed.read(n)==Path("web/embed",n).read_bytes()
with zipfile.ZipFile(bundle,"w") as out:
    for name,data in sorted(files.items()):
        out.writestr(zipfile.ZipInfo(name),data,compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(bundle) as out:
    assert out.testzip() is None and all(out.read(n)==b for n,b in files.items())
print(bundle.name,hashlib.sha256(bundle.read_bytes()).hexdigest())
