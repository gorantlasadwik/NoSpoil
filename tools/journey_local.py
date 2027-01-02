"""Exercise the unpublished Windows build in isolated install and evidence folders."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

repo = Path(__file__).resolve().parents[1]
proof = repo / 'build/local-checks'
proof.mkdir(exist_ok=True)
hashes = json.loads((repo / 'evidence/release-081.json').read_bytes())['packages']


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_install(root, archive, active):
    assert active in (root / 'NoSpoil.cmd').read_text()
    assert json.loads((root / 'versions.json').read_bytes())['versions'][0]['id'] == active
    with zipfile.ZipFile(archive) as package:
        for name in package.namelist():
            assert package.read(name) == (root / active / name).read_bytes()


def run(work):
    root = work / 'install'
    lab = work / 'research/lab'
    lab.mkdir(parents=True)
    (work / 'evidence').mkdir()
    (work / 'fixtures').mkdir()
    for name in ['research/lab/demo.mp4', 'research/lab/demo.srt', 'fixtures/witness.srt',
                 'fixtures/witness.words.json', 'fixtures/expected.srt']:
        shutil.copyfile(repo / name, work / name)
    env = os.environ.copy()
    shell = shutil.which('pwsh.exe') or 'powershell.exe'

    def invoke(*args, **kwargs):
        return subprocess.run(args, cwd=work, env=env, check=True, **kwargs)

    def manage(action, *args):
        invoke(shell, '-NoProfile', '-NonInteractive', '-File',
               repo / 'tools/install.ps1', '-Action', action, '-Root', root, *args)

    before = repo / 'build/NoSpoil-desktop-0.8.1.zip'
    after = repo / 'build/NoSpoil-desktop-local.zip'
    old, current = hashes[before.name], digest(after)
    assert old == digest(before) and old != current
    # A missing script must not pass as the older package layout.
    damaged = work / "missing-platforms.zip"
    with zipfile.ZipFile(after) as source, zipfile.ZipFile(damaged, "w") as out:
        assert "platforms.js" in source.namelist()
        for entry in source.namelist():
            if entry != "platforms.js":
                out.writestr(entry, source.read(entry))
    refused = subprocess.run([shell, "-NoProfile", "-NonInteractive", "-File",
        repo / "tools/install.ps1", "-Action", "install", "-Root", work / "bad",
        "-Archive", damaged, "-ExpectedHash", digest(damaged)], capture_output=True)
    assert refused.returncode != 0 and b"Missing platform routes" in refused.stderr
    print("PASS desktop missing service table rejected", flush=True)
    for archive, key in [(before, old), (after, current)]:
        manage('install', '-Archive', archive, '-ExpectedHash', key)
        verify_install(root, archive, key)
    # A file unrelated to the managed product must survive rollback and removal.
    sentinel = root / 'notes.txt'
    sentinel.write_bytes(b'keep')
    env['NOSPOIL_TEST_PAGE'] = str(root / current / 'index.html')
    for channel in ['chrome', 'msedge']:
        invoke(sys.executable, repo / 'tools/browser_test.py', channel)
        out = lab / 'demo.nospoil.en.srt'
        assert out.is_file()
        out.rename(lab / (channel + '.srt'))
    assert (lab / 'chrome.srt').read_bytes() == (lab / 'msedge.srt').read_bytes()
    print('PASS identical offline SRT', digest(lab / 'chrome.srt'), flush=True)
    changed = lab / 'చెల్లి.srt'
    shutil.copyfile(lab / 'chrome.srt', changed)
    folder = Path(shutil.which('vlc.exe')).parent
    env['VLC_PLUGIN_PATH'] = str(folder / 'plugins')
    env['PATH'] = str(folder) + os.pathsep + env['PATH']
    invoke(shell, '-NoProfile', '-NonInteractive', '-Command',
           "(Get-Item -LiteralPath (Join-Path (Split-Path (Get-Command vlc.exe).Source) 'libvlc.dll')).VersionInfo.FileVersion")
    invoke(Path(env['WINDIR']) / 'Microsoft.NET/Framework/v4.0.30319/csc.exe',
           '/nologo', '/platform:x86', '/out:probe.exe', repo / 'tools/VlcProbe.cs')
    with (work / 'vlc.log').open('wb') as log:
        invoke(work / 'probe.exe', lab / 'demo.mp4', lab / 'demo.srt', changed, stderr=log)
    assert digest(lab / 'demo.srt') == digest(repo / 'research/lab/demo.srt')
    manage('rollback')
    verify_install(root, before, old)
    manage('remove')
    assert list(root.iterdir()) == [sentinel] and sentinel.read_bytes() == b'keep'
    for image in (work / 'evidence').glob('*-081.png'):
        shutil.copyfile(image, proof / ('journey-' + image.name.replace('-081.png', '.png')))
    print('PASS isolated install, upgrade, offline editor export, VLC seek, restoration, rollback and removal')


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(prefix='nospoil local ') as folder:
        run(Path(folder))
