#!/bin/sh
# Run only in the disposable player container on an isolated 1100x760 Xvfb display.
. /test/tools/player_setup.sh
vlc --version | head -1
mkdir -p ~/.local/share/vlc/lua/extensions ~/.local/share/vlc/lua/intf
cp /test/adapters/vlc/nospoil.lua ~/.local/share/vlc/lua/extensions
cp /test/tools/vlc_observer.lua ~/.local/share/vlc/lua/intf/
start(){
 : >/tmp/current
 vlc --extraintf luaintf --lua-intf vlc_observer -I qt --no-qt-privacy-ask --no-audio --no-metadata-network-access --no-sub-autodetect-file --sub-file /tmp/source.srt --start-time=4 --width=640 --height=360 -vv /tmp/episode.mp4 >/tmp/vlc.log 2>&1 &
 pid=$!
 sleep 5
 main=$(xdotool search --name "VLC media player" | head -1)
 xdotool windowfocus "$main"
}
sid(){ tail -1 /tmp/current | cut -d' ' -f1; }
stop(){
 xdotool windowfocus "$main" key ctrl+q
 wait "$pid"
 if grep -Ei 'error while running script .*nospoil' /tmp/vlc.log; then exit 1; fi
}
toggle(){
 xdotool windowfocus "$main" key alt+i
 sleep 1
 xdotool mousemove 645 394 click 1
 sleep 1
}
button(){
 id=$(xdotool search --onlyvisible --name 'NoSpoil lab' | head -1)
 test -n "$id"
 xdotool mousemove --window "$id" "$1" 43 click 1
 sleep 1
}
other=unselected
for phase in unconfirmed confirmed restored; do
 start
 source=$(sid)
 test "$source" -ge 0
 toggle
 button 50
 grep -q 'Clicking .*Load sidecar' /tmp/vlc.log
 test "$(sid)" = "$source"
 if [ "$phase" != unconfirmed ]; then
   xdotool windowfocus "$main" key v
   sleep 1
   other=$(sid)
   test "$other" -ge 0 && test "$other" != "$source" || exit 1
   button 181
   grep -q 'Clicking .*Confirm new track' /tmp/vlc.log
   if [ "$phase" = restored ]; then
      button 296
      grep -q 'Clicking .*Return to source' /tmp/vlc.log
      test "$(sid)" = "$source"
   fi
 fi
 toggle
 if xdotool search --onlyvisible --name 'NoSpoil lab' >/dev/null; then exit 1; fi
 test "$(sid)" = "$source"
 echo "PASS $phase extension deactivation, original $source selected, sidecar $other"
 stop
done
mv ~/.local/share/vlc/lua/extensions/nospoil.lua /tmp/disabled.lua
start
test "$(sid)" = "$source"
xdotool windowfocus "$main" key alt+i
sleep 1
xdotool key Escape
if grep -i nospoil /tmp/vlc.log | grep -i 'extension'; then exit 1; fi
test "$(sid)" = "$source"
stop
sha256sum --check /tmp/original.sha
echo PASS VLC removal and restart with native subtitles selected
