"""Build an unpublished Companion from the verified preceding extension bundle."""
from pathlib import Path
import hashlib
import json
import zipfile

base=Path("build/NoSpoil-companion-0.8.1.zip")
expected=json.loads(Path("evidence/release-081.json").read_bytes())["packages"][base.name]
if hashlib.sha256(base.read_bytes()).hexdigest()!=expected:
    raise ValueError("Use a verified v0.8.1 Companion ZIP")
root=Path("build/companion-local")
root.mkdir(exist_ok=True)
archive=Path("build/NoSpoil-companion-local.zip")
if root.is_symlink() or archive.is_symlink():
    raise RuntimeError("Use a plain local build directory")
with zipfile.ZipFile(base) as original, zipfile.ZipFile(archive,"w") as out:
    for name in original.namelist()+["platforms.js","align.js"]:
        assert Path(name).name==name
        src=Path("web/companion")/name
        if name in ("languages.js","local.js"):
            src=Path("web")/name
        data=src.read_bytes() if src.is_file() else original.read(name)
        if name=="manifest.json":
            manifest=json.loads(data)
            previous=json.loads(original.read(name))
            assert manifest["permissions"]==previous["permissions"]+["contextMenus"]
            assert set(manifest["commands"])=={"_execute_action"}
            assert {**previous,"permissions":manifest["permissions"],"commands":manifest["commands"]}==manifest
            manifest.update(version="0.8.7",version_name="0.8.7 local")
            data=json.dumps(manifest,indent=2).encode()
        if name=="companion.md":
            data=Path('docs/companion-local.md').read_bytes()+b"\n"+original.read(name)
        dst=root/name
        if dst.is_symlink():raise RuntimeError("Check the build directory")
        dst.write_bytes(data)
        out.writestr(zipfile.ZipInfo(name),data,compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(archive) as check:
    assert set(check.namelist())=={p.name for p in root.iterdir()}
    assert all((root/n).read_bytes()==check.read(n) for n in check.namelist())
print(archive.name,hashlib.sha256(archive.read_bytes()).hexdigest())

# Reuse the verified binary, wasm and launchers. Keep the offline edition's
# original permission set. It only uses Companion as the editor's lookup pane.
for kind in ("desktop","extension"):
    old=Path(f"build/NoSpoil-{kind}-0.8.1.zip")
    expected=json.loads(Path("evidence/release-081.json").read_bytes())["packages"][old.name]
    if hashlib.sha256(old.read_bytes()).hexdigest()!=expected:
        raise ValueError("Invalid base package for "+kind)
    dest=Path(f"build/NoSpoil-{kind}-local.zip")
    folder=Path(f"build/{kind}-local")
    if dest.is_symlink() or folder.is_symlink():
        raise RuntimeError("Use local files")
    folder.mkdir(exist_ok=True)
    with zipfile.ZipFile(old) as before,zipfile.ZipFile(dest,"w") as after:
        for name in before.namelist()+["platforms.js","align.js"]:
            assert Path(name).name==name and not (folder/name).is_symlink()
            if name in ("platforms.js","align.js"):
                data=(root/name).read_bytes()
            elif name=="catalog.py":
                data=Path("tools/catalog.py").read_bytes()
            elif name in ("languages.js","local.js","companion.css","companion.html","companion.js"):
                data=(root/name).read_bytes()
            else:
                data=before.read(name)
            if kind=="desktop" and name=="worker-source.js":
                marker=b"const dialogueWorkerCode="
                assert data.count(marker)==1
                data=data.split(marker)[0]+marker+json.dumps((root/"languages.js").read_text("utf8")).encode()+b";"
            if name=="manifest.json":
                m=json.loads(data)
                m["version_name"]="Local workspace"
                data=json.dumps(m,indent=2).encode()
            (folder/name).write_bytes(data)
            after.writestr(zipfile.ZipInfo(name),data,compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(dest) as check:
        assert set(check.namelist())=={p.name for p in folder.iterdir()}
        assert all((folder/n).read_bytes()==check.read(n) for n in check.namelist())
    print(dest.name,hashlib.sha256(dest.read_bytes()).hexdigest())
