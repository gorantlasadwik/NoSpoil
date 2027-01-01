set -eu
cd /work
export CARGO_TARGET_DIR=/tmp/target
cargo --config research/lab/vendor.toml build --offline --locked --release --example job
cd /tmp/compare
rustc -C opt-level=3 -C target-cpu=generic /source/jobs.rs -o jobs
./jobs
