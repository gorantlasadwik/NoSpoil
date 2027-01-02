"""Build a local owner integration. Uses the verified desktop WebAssembly parser."""
from pathlib import Path
import hashlib, zipfile, re, json
root=Path("build")
source=Path("adapters")
def collect():
    files={name:(source/name).read_bytes() for name in ("sdk.mjs","handoff.mjs","settings.css","player.css","player.html","player.js")}
    script=re.sub(rb"(?m)^export ",b"",files["sdk.mjs"])
    files["owner.js"]=b'"use strict";\nconst NoSpoil=(()=>{\n'+script+b'\nreturn Object.freeze({mountSettings,capabilities});\n})();\n'
    with zipfile.ZipFile(root/"NoSpoil-desktop-local.zip") as z:
        for name in ("worker-source.js","languages.js","LICENSE","NOTICE.md","sbom.json"):
            files[name]=z.read(name)
    assert files["languages.js"]==Path("web/languages.js").read_bytes()
    assert json.loads(files["worker-source.js"].split(b"const dialogueWorkerCode=")[1].rstrip(b";"))==files["languages.js"].decode()
    files["README.md"]=Path("docs/player-owner.md").read_bytes()
    return files
if __name__=="__main__":
    path=root/"NoSpoil-player-local.zip"
    with zipfile.ZipFile(path,"w") as z:
        for name,data in collect().items():
            z.writestr(zipfile.ZipInfo(name),data,compress_type=zipfile.ZIP_DEFLATED)
    print(path.name,hashlib.sha256(path.read_bytes()).hexdigest())
