set -eu
cd /tmp/compare
export BLOOD_CPU=generic BLOOD_JOBS=1
cp /source/main.blood .
rustc -C opt-level=3 -C target-cpu=generic /source/main.rs -o rust-test
/tmp/blood/blood build --release --opt 3 --offline -o blood-test
printf '00:00:12,000 --> 00:00:17,200\n' >timing.txt
./blood-test
./rust-test
