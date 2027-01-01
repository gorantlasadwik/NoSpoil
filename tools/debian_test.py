"""Build CLI-only packages from local Rust source in fresh offline Debian containers."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
import subprocess,hashlib,sys
image="rust@sha256:80ef3a39857119e38e07dec5b547e64e0834a0454a94786fd3b4addf82d18f97"
here=Path.cwd()
def container(mounts,script):
    cmd=['docker','run','--rm','--network=none','--cap-drop=ALL','--security-opt=no-new-privileges','--memory=2g','--cpus=2','--workdir=/work','--env=CARGO_TARGET_DIR=/tmp/target','--env=SOURCE_DATE_EPOCH=1798761600']
    for dest,src in mounts.items():
        cmd.extend(['--mount',f'type=bind,src={Path(src).resolve()},dst=/work/{dest},readonly'])
    p=subprocess.run([*cmd,image,'sh','-ec',script],capture_output=True)
    if p.returncode:
        print(p.stderr.decode(errors="replace")[-1400:],file=sys.stderr)
        raise RuntimeError('container check')
    return p.stdout
def build(root,version):
    mounts={s:root/s for s in ['src','Cargo.toml','Cargo.lock','LICENSE','docs/NOTICE.md','docs/sbom.json']}
    mounts.update({'vendor':here/'research/lab/vendor'})
    script="""printf '[source.crates-io]\\nreplace-with = "local"\\n[source.local]\\ndirectory = "/work/vendor"\\n' >/tmp/offline.toml
cargo --config /tmp/offline.toml build --offline --locked --release --bin nospoil >&2
mkdir -p /tmp/pkg/DEBIAN /tmp/pkg/usr/bin /tmp/pkg/usr/share/doc/nospoil-cli
install -m755 /tmp/target/release/nospoil /tmp/pkg/usr/bin/nospoil
cat LICENSE docs/NOTICE.md > /tmp/pkg/usr/share/doc/nospoil-cli/copyright
install -m644 docs/NOTICE.md docs/sbom.json /tmp/pkg/usr/share/doc/nospoil-cli/
cat >/tmp/pkg/DEBIAN/control <<'CONTROL'
Package: nospoil-cli
Version: VERSION
Architecture: amd64
Maintainer: NoSpoil local build <noreply@localhost.invalid>
Depends: libc6 (>= 2.41), libgcc-s1
Description: Local NoSpoil subtitle inspection and timing CLI
CONTROL
dpkg-deb --root-owner-group -Zgzip --build /tmp/pkg /tmp/pkg.deb >&2
cat /tmp/pkg.deb""".replace("VERSION",version)
    data=container(mounts,script)
    assert data.startswith(b'!<arch>\n')
    print('PASS Debian CLI package',version,len(data),hashlib.sha256(data).hexdigest(),flush=True)
    return data
def trial(old,new):
    mounts={'old.deb':old,'new.deb':new,'fixtures':here/'fixtures'}
    print(container(mounts,"""set -eux
test ! -e /usr/bin/nospoil
dpkg --version | head -1
# Isolated, fresh package database. No maintainer scripts, no filesystem mounts writable.
root=/tmp/root
mkdir -p "$root/var/lib/dpkg/updates" "$root/var/lib/dpkg/info" "$root/home/viewer"
cp /var/lib/dpkg/status "$root/var/lib/dpkg/status"
cp /var/lib/dpkg/info/*.list "$root/var/lib/dpkg/info/"
pkg(){ dpkg --root="$root" --path-include="/usr/share/doc/nospoil-cli/*" --no-triggers "$@" >&2; }
tool="$root/usr/bin/nospoil"
project="$root/home/viewer/title.json"
pkg -i old.deb
"$tool" project fixtures/witness.srt "$project" fixture-v1 en 1:4:15100000 >/dev/null
sha256sum "$project" >/tmp/check
"$tool" validate fixtures/witness.srt "$project" >/dev/null
pkg -i new.deb
test -s "$root/usr/share/doc/nospoil-cli/NOTICE.md"
test -s "$root/usr/share/doc/nospoil-cli/sbom.json"
"$tool" export fixtures/witness.srt "$project" /tmp/new.srt >/dev/null
cmp /tmp/new.srt fixtures/expected.srt
pkg -i old.deb
"$tool" validate fixtures/witness.srt "$project" >/dev/null
pkg --purge nospoil-cli
test ! -e "$tool"
test ! -e "$root/usr/share/doc/nospoil-cli/NOTICE.md"
sha256sum -c /tmp/check
echo PASS clean dpkg root, project created by 0.5.0, 0.6.0 export, rollback, purge, project intact
""").decode())
if __name__=='__main__':
    previous=Path('research/lab/pre06/NoSpoil-source-and-evidence.zip')
    out=Path('build/nospoil-cli_0.6.0_amd64.deb')
    with TemporaryDirectory(dir='research/lab') as tmp:
        root=Path(tmp)
        with ZipFile(previous) as z:
            for s in z.namelist():
                if s in ('Cargo.toml','Cargo.lock','LICENSE') or s in ('docs/NOTICE.md','docs/sbom.json') or s.startswith('src/'):
                    assert '..' not in Path(s).parts
                    z.extract(s,root)
        old=root/'old.deb'
        old.write_bytes(build(root,'0.5.0'))
        candidate=root/'new.deb'
        candidate.write_bytes(build(here,'0.6.0'))
        trial(old,candidate)
        out.write_bytes(candidate.read_bytes())
        out.with_suffix('.sha256').write_text(hashlib.sha256(out.read_bytes()).hexdigest()+'  '+out.name+'\n')
