$ErrorActionPreference = "Stop"
$root=(Get-Location).Path
Set-Content research/lab/vendor.toml @'
[source.crates-io]
replace-with = "vendored-sources"
[source.vendored-sources]
directory = "/work/research/lab/vendor"
'@
$flags=@('run','--rm','--network=none','--cap-drop=ALL','--security-opt=no-new-privileges','--memory=2g','--cpus=3','--workdir=/work','--env=CARGO_TARGET_DIR=/tmp/target')
foreach ($item in 'Cargo.toml','Cargo.lock','src','examples','fixtures','tests','research/lab/vendor','research/lab/vendor.toml') {
 $flags+=@('--mount',"type=bind,src=$root\$item,dst=/work/$item,readonly")
}
$script=@'
set -eu
rustc -V
cargo --config research/lab/vendor.toml test --offline --locked
cargo --config research/lab/vendor.toml build --offline --locked --release
/tmp/target/release/nospoil export fixtures/witness.srt fixtures/golden.json /tmp/out.srt
cmp fixtures/expected.srt /tmp/out.srt
sha256sum /tmp/out.srt
'@
docker.exe @flags rust@sha256:80ef3a39857119e38e07dec5b547e64e0834a0454a94786fd3b4addf82d18f97 sh -c ($script.Replace("`r","")) 2>&1 | Set-Content evidence/linux.txt
if ($LASTEXITCODE -ne 0) {throw 'Linux failed'}
Get-Content evidence/linux.txt -Tail 6


