#!/bin/sh
. /test/tools/player_setup.sh
mpv --version | head -1
cd /tmp
mkdir -p profile/scripts
cp /test/adapters/mpv/nospoil.lua profile/scripts/nospoil.lua
mpv --config-dir=/tmp/profile --sub-auto=no --audio=no --vo=null --terminal=yes --script=/test/tools/mpv_test.lua --sub-file=/tmp/source.srt /tmp/episode.mp4 /tmp/episode.mp4 > /tmp/mpv.log
grep NSCHECK /tmp/mpv.log
if grep -q 'FAIL' /tmp/mpv.log; then exit 1; fi
grep -q 'next episode PASS' /tmp/mpv.log
mv profile/scripts/nospoil.lua /tmp/disabled.lua
cat >/tmp/player_check.lua <<'LUA'
mp.register_event("file-loaded",function()
  mp.set_property_bool("pause",true)
  mp.commandv("script-message-to","nospoil","attach")
  mp.add_timeout(.5,function()mp.commandv("seek","13","absolute+exact")end)
  mp.add_timeout(1.5,function()
    local n=0
    for _,t in ipairs(mp.get_property_native("track-list",{})) do
      if t.type=="sub" then n=n+1 end
    end
    if n~=1 or not mp.get_property("sub-text",""):match("my sister") then mp.commandv("quit",14);return end
    print("PASS removed script cannot change original caption or add tracks")
    mp.commandv("quit",0)
  end)
end)
mp.add_timeout(15,function()mp.commandv("quit",1)end)
LUA
mpv --config-dir=/tmp/profile --sub-auto=no --audio=no --vo=null --terminal=yes --script=/tmp/player_check.lua --sub-file=/tmp/source.srt /tmp/episode.mp4 > /tmp/removed.log
grep 'PASS removed' /tmp/removed.log
sha256sum --check /tmp/original.sha
