set -eu
cd /tmp/compare
rustc -C opt-level=3 -C target-cpu=generic /source/driver.rs -o runner
./runner
