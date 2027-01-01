# Run in a fresh directory after cargo vendor and research/blood_fetch.py.
$ErrorActionPreference='Stop'
$tag='rust@sha256:80ef3a39857119e38e07dec5b547e64e0834a0454a94786fd3b4addf82d18f97'
$root=(Get-Location).Path
$flags=@('run','--rm','--network=none','--security-opt=no-new-privileges','--memory=3g','--cpus=2')
$mounts=@{'research/lab/blood.tar.gz'='/compiler.tar.gz';'research/lab/debs'='/packages';'research/blood'='/source';'src'='/work/src';'Cargo.toml'='/work/Cargo.toml';'Cargo.lock'='/work/Cargo.lock';'research/lab/vendor'='/work/research/lab/vendor';'research/lab/vendor.toml'='/work/research/lab/vendor.toml';'research/blood/job.rs'='/work/examples/job.rs'}
foreach($entry in $mounts.GetEnumerator()){
 $flags+=@('--mount',"type=bind,src=$root\$($entry.Key),dst=$($entry.Value),readonly")
}
$script=@'
set -e
dpkg -i /packages/*.deb >/dev/null
mkdir /tmp/blood
tar xzf /compiler.tar.gz -C /tmp/blood
cd /tmp
/tmp/blood/blood new compare >&2
sed 's/\r$//' /source/compile.sh | sh >&2
sed 's/\r$//' /source/jobs.sh | sh
'@
docker.exe @flags $tag sh -c ($script.Replace("`r","")) >evidence/jobs.csv
if($LASTEXITCODE){throw 'End-to-end comparison failed'}
Get-Content evidence/jobs.csv -Tail 3
