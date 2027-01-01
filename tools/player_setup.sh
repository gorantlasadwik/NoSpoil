set -eu
export XDG_RUNTIME_DIR=/tmp/runtime
mkdir -p "$XDG_RUNTIME_DIR"
chmod 700 "$XDG_RUNTIME_DIR"
ffmpeg -v error -f lavfi -i color=c=navy:s=640x360:r=10:d=40 -f lavfi -i anullsrc -shortest -c:v libx264 -pix_fmt yuv420p -c:a aac /tmp/episode.mp4
cp /test/fixtures/witness.srt /tmp/source.srt
cp /test/fixtures/expected.srt /tmp/episode.nospoil.en.srt
sha256sum /tmp/source.srt /tmp/episode.mp4 /tmp/episode.nospoil.en.srt >/tmp/original.sha
