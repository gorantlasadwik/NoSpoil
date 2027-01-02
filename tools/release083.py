"""Package the 0.8.3 snapshot. See README.md for the pinned inputs."""
from pathlib import Path
import hashlib
import json
import shutil
import subprocess
import sys
import zipfile

root = Path("build")
dest = root / "release-083"
dest.mkdir(exist_ok=True)
version = "0.8.3"
inputs = {
    "NoSpoil-companion-local.zip": "2ded90912348f25d8797db2072272b19c931f65f9682b515fca71d52806bc756",
    "NoSpoil-desktop-local.zip": "eed10d76bfb4bfbb01c5196219faeba4d253e99716d4ba2de1b9838434f41ec3",
    "NoSpoil-embed-local.pyz": "04f991e0bcbeee193011f391c83a7ac20073b11f1e8787e41d5851ea1d05261d",
    "NoSpoil-extension-local.zip": "608b15bdae729a48bf29e1b5085439de3009c758960c11f87e679bbceb039ab9",
    "NoSpoil-player-local.zip": "172dceb90b354ba75524cae205e64fbc7b7d9773b3be04cec24300ae1bfc1241",
    "NoSpoil-jobs-0.8.2.zip": "9345b779ed85a7619f44894160b8bc44158ce5c567b3583b0fceb6a2d782cc1a",
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def publish_bytes(name, data):
    if name == "manifest.json":
        m = json.loads(data)
        if m.get("version_name") != "Local workspace" or m["version"] != "0.8.1":
            raise ValueError("Unexpected manifest")
        m.update(version=version, version_name=version)
        return json.dumps(m, indent=2).encode()
    if name in ("README.md", "companion.md"):
        text = data.decode().replace("Local Companion · unreleased", "NoSpoil Companion · 0.8.3")
        text = text.replace("NoSpoil-jobs-0.8.1", "NoSpoil-jobs-0.8.2")
        text = text.replace("NoSpoil-companion-0.8.1", "NoSpoil-companion-0.8.3")
        text = text.replace("Subtitle timing · 0.8.1", "Subtitle timing · 0.8.3")
        text = text.replace("# NoSpoil Companion · 0.8.1", "# Companion setup")
        text = text.replace("an unpublished test package", "a reference package for authorized players")
        return text.encode()
    return data


if not __debug__:
    raise RuntimeError("Run without -O")
for script in ("companion_local", "embed_local", "owner_local"):
    subprocess.run([sys.executable, "tools/"+script+".py"], check=True)
for name, sha in inputs.items():
    src = root / name
    out = dest / name.replace("-local.", "-"+version+".")
    if digest(src) != sha or out.is_symlink():
        raise ValueError(name)
    if name.endswith(".pyz") or "jobs-" in name:
        shutil.copyfile(src, out)
        assert digest(out) == sha
    else:
        with zipfile.ZipFile(src) as before, zipfile.ZipFile(out, "w") as after:
            for n in before.namelist():
                assert Path(n).name == n
                after.writestr(zipfile.ZipInfo(n), publish_bytes(n, before.read(n)),
                               compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(src) as before, zipfile.ZipFile(out) as after:
        assert after.testzip() is None and before.namelist() == after.namelist()
        for n in after.namelist():
            a, b = before.read(n), after.read(n)
            if n == "manifest.json" and "jobs-" not in name:
                assert json.loads(b) == dict(json.loads(a), version=version, version_name=version)
            elif n not in ("README.md", "companion.md"):
                assert a == b, n
    print(out.name, digest(out))
