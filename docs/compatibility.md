# Compatibility · local observations · Windows 11 build 26300

No controlled-playback adapter is certified. OS build numbers and installed binaries are captured locally, not distribution promises. Unknown combinations default to level 0. The following trials use owned, synthetic files. Region of service accounts is unknown. No account or streaming content was accessed.

|Surface|Observed|Release boundary|
|---|---|---|
|Native Windows GNU, Linux x64 container|Golden output identical. Same physical machine.|Offline CLI. No second independent reference laptop.|
|Chrome 159.0.8154.113, Edge 159.0.4402.78|Offline local page, real video seek/play, keyboard restoration and WebAssembly export. See journey.txt and owned.txt.|Offline editor. No claim for every codec, PiP, high DPI or screen reader.|
|Firefox 162.0.2|Original playback, manual split, seek and restore. Temporary Firefox-specific manifest installed and removed. See firefox-final.txt and restricted startup errors in firefox-current.txt.|No extension signoff.|
|Chromium 156.0.8078.4|Unpacked MV3 local Wasm on Chromium and Edge 159.0.4402.78, extension-last.txt.|Chrome 159 rejected the legacy launch flag. Temporary Selenium installation passed, including native cue preservation during removal. Zero site grants. See chrome-removal.txt.|
|Safari|No macOS test environment.|Off.|
|VLC 3.0.24 x86|File trial in installed LibVLC with selected tracks, speed, backward seek and rendered PNGs. UTF-8 Telugu filename. Source visible after reseek.|Level 1 evidence limited to software-rendered LibVLC. GUI and plug-in unqualified. Blank mid-cue frame before reseek blocks automatic replacement.|
|mpv v0.41.0-dev-g41f6a6450|Headless actual script, selection, text, backward seek, speed command, repeated attach and playlist advance, mpv.txt.|File and experimental Lua trial. Verified clean restart after process termination. No installed GUI or in-process crash qualification.|
|Kodi, Plex, Jellyfin|Kodi local resolver and test archive passed file and edition checks in kodi.txt. Eight local CLI plan, write and collision trials for Plex and Jellyfin, library.txt.|Off until indexing, remote navigation, episode and removal checks.|
|MPC-HC, IINA, PotPlayer, TV and mobile|Chrome desktop touch emulation, 64 px text, directional seek, fullscreen and cold reload passed in mobile.txt. No physical device proof.|Off.|
|YouTube|Local creator file and manual companion only. API and watch site off.|No provider control, grant or upload.|
|Netflix, JioHotstar India, Prime Video|Independent denials recorded in G0.|No site access. Separate authorised files only.|

## Adapter operation

The desktop and extension do not install host scripts. For an isolated mpv session, place the approved English file at the exact video stem plus .nospoil.en.srt. Run `mpv.exe --no-config --sub-auto=no --script=adapters/mpv/nospoil.lua --sub-file=original.srt movie.mp4`. Send `script-message-to nospoil attach` and `script-message-to nospoil detach` from the mpv console. Close that session to remove all bindings. The script uses no default keys. It records only tracks added during activation and respects changed selections. If needed select the source in the player menu.

The VLC lab extension tracks the selected subtitle through spu-es and attempts a same-position seek after restore. The [matching interface](https://github.com/videolan/vlc/blob/3.0.24/share/lua/README.txt) and installed LibVLC are separate evidence. The local player now yields to active native text, tested at three speeds in player-boundary.txt. No proof for a killed Lua extension. Keep it outside automatic installation. Kodi has a local service test ZIP. Its resolver rechecks the selected file, samples three regions and rejects a stale subtitle. No installed Kodi trial. Library plans require exact edition stems and never overwrite a pre-existing sidecar. No server refresh was attempted.

The local MV3 package can be loaded unpacked into a disposable test browser. It adds a popup link to a separate extension tab. Close that tab and remove the extension through the browser manager. It has no activeTab, host permissions, content scripts, background listeners, downloads API or native bridge. All executable code is packaged. Permissions must be reviewed again before a store release.

## Removal and restoration

The [Chromium extension announcement](https://groups.google.com/a/chromium.org/g/chromium-extensions/c/1-g8EFx2BBY/m/my-groups) describes the Chrome launch flag change. The [Selenium Chrome API](https://www.selenium.dev/selenium/docs/api/py/selenium_webdriver_chrome/selenium.webdriver.chrome.webdriver.html) provided an alternative for a temporary profile. In chrome-removal.txt an unrelated owned player kept one active native cue through uninstall, resumed at 1.25× and sought backward. This does not exercise a streaming site.

In host-recovery-03.jsonl, terminating a temporary mpv instance with the alternate track active and launching a new session without the script restored original text. Two LibVLC restarts on a dual-audio clip matched the paused original at 12.500 s following a same-position seek, in 103 and 120 ms. Resumed frames matched too. The earlier blank frame during ordinary track switching remains relevant to players without reseek.

## Connected companion in 0.4.0

The separate Companion package takes an active-tab grant and optional permissions. The offline extension above remains unchanged in access scope. Chromium 156 and Edge 159 exercised an ordinary video in an isolated granted origin, including title, pause, rate, seek, track deference and episode reset. Chromium 156 also loaded real SRT data from three online catalogs. The Archive file test used a temporary pre-granted copy. Chrome 159 and Firefox trials above apply to the offline edition. No connected Firefox package, manual toolbar grant certification, provider login or third-party playback guarantee. See [companion guide](companion.md) and [catalog decisions](../research/subtitle-sources.md).

## 0.5.0 verification

Chromium 156 and Edge 159 passed local-first lookup and intercepted outage, malformed data and short-track tests. Chromium 156 processed real caption files from five public sources, with file origins pregranted in a separate test profile for NASA, Blender and Archive. No authenticated online provider, commercial player or browser prompt certification. Chrome and Edge passed the script editor checks. The offline extension retains zero site grants. See companion*.txt, script-ui.txt, extension-last.txt, host-recovery-05.jsonl and pack-languages.txt in evidence.

## 0.6.0 verification

Windows 11 x64 build 26300 and Debian 13 x64 CLI in a container on the same laptop. Windows 0.5.0 project import, export through LibVLC and rollback, Linux CLI package upgrade and purge, Chrome 159 and Edge 159 exact boundary, Chromium 156 and Edge 159 Companion revocation, and Firefox 162 local installation checks are recorded in docs/acceptance.md. Firefox has no verified active-tab Companion workflow. An actual signed-out YouTube terms page produced no attachment. Hosted creator workflows and partner playback remain unqualified.

The phrase field also received a computed colour contrast check on Chrome at widths 320, 860 and 1280. Text and field background measured 11.2 to 1. This supplements the automated scan. No claim about screen-reader or physical device usability follows from these checks.
