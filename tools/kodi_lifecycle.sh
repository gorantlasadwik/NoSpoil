#!/bin/sh
. /test/tools/player_setup.sh
kodi --version | head -1
mkdir -p ~/.kodi/addons ~/.kodi/userdata
echo '<advancedsettings><services><esallinterfaces>false</esallinterfaces></services></advancedsettings>' > ~/.kodi/userdata/advancedsettings.xml
cp -r /test/adapters/kodi/service.subtitles.nospoil ~/.kodi/addons/
for phase in installed removed; do
    echo "$phase" >/tmp/phase
    if [ "$phase" = removed ]; then
        mv ~/.kodi/addons/service.subtitles.nospoil /tmp/uninstalled
        mv /tmp/kodi-state.json /tmp/installed.json
    fi
    kodi -fs --standalone >/tmp/kodi-stdout 2>&1 &
    pid=$!
    sleep 7
    kodi-send --host=127.0.0.1 --action='RunScript(/test/tools/kodi_runner.py)'
    for i in $(seq 1 38); do
        if [ -e /tmp/kodi-state.json ]; then break; fi
        sleep 1
    done
    if [ ! -s /tmp/kodi-state.json ]; then
        tail -8 /tmp/kodi-stdout
        tail -20 ~/.kodi/temp/kodi.log
        exit 1
    fi
    cat /tmp/kodi-state.json; echo
    grep -q '"pass": true' /tmp/kodi-state.json
    wait "$pid"
done
sha256sum --check /tmp/original.sha
echo PASS Kodi lifecycle
