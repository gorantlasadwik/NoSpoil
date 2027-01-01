# Compatibility · local observations · Windows 11 build 26300

No controlled-playback adapter is certified. OS build numbers and installed binaries are captured locally, not distribution promises. Unknown combinations default to level 0. The following trials use owned, synthetic files. Region of service accounts is unknown. No streaming subscriber account or protected streaming content was accessed.

|Surface|Observed|Release boundary|
|---|---|---|
|Native Windows GNU, Linux x64 container|Golden output identical. Same physical machine.|Offline CLI. No second independent reference laptop.|
|Chrome 159.0.8154.113, Edge 159.0.4402.78|Offline local page, real video seek/play, keyboard restoration and WebAssembly export. See journey-07.txt and owned.txt.|Offline editor. No claim for every codec, PiP, high DPI or screen reader.|
|Firefox 162.0.2|Original playback, manual split, seek and restore. Temporary Firefox-specific manifest installed and removed. See firefox-final.txt and restricted startup errors in firefox-current.txt.|No extension signoff.|
|Chromium 156.0.8078.4|Unpacked MV3 local Wasm on Chromium and Edge 159.0.4402.78, extension-last.txt.|Chrome 159 rejected the legacy launch flag. Temporary Selenium installation passed, including native cue preservation during removal. Zero site grants. See chrome-removal.txt.|
|Safari|No macOS test environment.|Off.|
|VLC 3.0.24 x86|File trial in installed LibVLC with selected tracks, speed, backward seek and rendered PNGs. UTF-8 Telugu filename. Source visible after reseek.|Level 1 evidence limited to software-rendered LibVLC. GUI and plug-in unqualified. Blank mid-cue frame before reseek blocks automatic replacement.|
|mpv v0.41.0-dev-g41f6a6450|Headless actual script, selection, text, backward seek, speed command, repeated attach and playlist advance, mpv.txt.|File and experimental Lua trial. Verified clean restart after process termination. No installed GUI or in-process crash qualification.|
|Kodi, Plex, Jellyfin|Kodi local resolver and test archive passed file and edition checks in kodi.txt. Eight local CLI plan, write and collision trials for Plex and Jellyfin, library.txt.|Historical file-only trials. See 0.7.0 below for host indexing and restoration.|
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

## 0.7.0 verification

| Target | Observed result | Limits |
| --- | --- | --- |
| Windows desktop and optional helper | [Clean runner](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53118623505/job/164488546628) upgraded real 0.6.0 packages, validated saved work, reversed the update and removed the helper registrations. [Windows GNU archives](../evidence/journey-07.txt) completed the playback journey. | Unsigned portable release. Registry changes tested only on the temporary runner. |
| Chromium browsers | [Chrome and Edge](../evidence/worker-07.txt) loaded 5,000 cues, ignored late results and removed highlights in Viewer. [Chrome](../evidence/extension-07.txt) installed, replaced, reverted and removed each extension in a clean profile. | Firefox has a [separate local test](../evidence/firefox_test-07.txt). No store distribution. |
| VLC 3.0.24 and LibVLC | [Real Qt session](../evidence/vlc-07.txt) tested an unconfirmed attach, a confirmed change and explicit restoration, then removed the extension. [Windows LibVLC](../evidence/libvlc-07.txt) checked restored pixels. | The test extension requires explicit subtitle selection. A change made outside the extension remains under viewer control. Use a seek to refresh paused captions. |
| mpv 0.40 | [Real player](../evidence/mpv-07.txt) changed tracks, sought backwards, restored the original and ignored an attachment request after removal. | Local files only. |
| Kodi 21.2 | [Runtime](../evidence/kodi-07.txt) installed, enabled and disabled the service, checked its local resolver and observed the original track after removal. | No automatic selection, remote-control usability or add-on store verification. |
| Jellyfin 12.4.0 | [Indexing](../evidence/jellyfin-07.txt) before installation, after refresh with added files and after removal. Both cuts retained the original English and Telugu tracks and none became forced. | Test server with generated movies and a read-only library. No streaming client or authentication integration. |
| Plex 1.43.6.11212 | [Index, remove and restore](../evidence/plex-07.txt) with one directory per title, separate English and Telugu translations and a forced metadata refresh. The [plain library scan](../evidence/plex-scan-07.txt) also passed. Both originals remained for each title. | The [shared folder trial](../evidence/plex-shared-folder-07.txt) failed. Allow time for processing and check the actual track list. No client playback or remote account tested. |
| Companion and catalog files | [Live requests](../evidence/companion-live-07.txt), [byte preservation](../evidence/companion-07.txt) and [31 distinct publisher files](../evidence/caption-matrix-07.json). | Edition, attribution, encoding and rights remain file-specific. Readable enabled tracks on ordinary authorized HTML video only. |
| G6 | [Keyboard](../evidence/keyboard-07.txt), [five accessibility states](../evidence/axe-07.json), [touch emulation](../evidence/mobile-07.txt), [restricted origins](../evidence/rights_test-07.txt) and [paced ASR](../evidence/endurance-07.json). | No physical mobile, screen-reader study, automatic live intervention, protected-host access or user-study qualification. |

The test server uses the [official Jellyfin container](https://jellyfin.org/docs/general/installation/container/) and the [movie naming guide](https://jellyfin.org/docs/general/server/media/movies/). The Plex test uses a temporary [Plex container](https://github.com/plexinc/pms-docker) without account linking and [external subtitle files](https://support.plex.tv/articles/200471133-adding-local-subtitles-to-your-media/). No test profile or media is included in the archives.

## 0.8.0 checks

Edge 159.0.4402.78 and Chrome 159.0.8154.113 each recorded all 1,100 expected [Edge](../evidence/playback-edge-08.json) and [Chrome](../evidence/playback-loaded-08.json) transitions and recovered after a [controlled clock fault](../evidence/clock-08.jsonl). Longest measured seeks were 72.5 ms and 42.2 ms respectively. The Windows [LibVLC check](../evidence/libvlc-08.txt) observed restoration. [Firefox](../evidence/firefox-08.txt) covers manual split and seek only. [Mobile tests](../evidence/mobile-08.txt) used emulation.

The opt-in [PCM command](offline/README.md#delayed-speech-preview-and-language-review-in-080) was tested on Windows with English weights. It does not attach to a streaming service. Provisional text changes and cannot trigger an edit. The five-minute replays do not establish low-end performance or long-session reliability. Other host observations above retain their original test versions.

## 0.8.1 playback and lookup

| Situation | Available route | Evidence or limit |
| --- | --- | --- |
| Local video and existing SRT or VTT | Open track in the offline editor | [Offline Windows and VLC](../evidence/journey-081.txt) |
| Local video missing subtitles | Find online, confirm query, then Use in editor | [Direct Commons and The Subtitle DB](../evidence/online-081.txt) |
| Catalog file blocked by browser policy | Run Online lookup.cmd and repeat the search | [All five public sources](../evidence/catalog-live-081.txt) on Chromium 156 and Edge 159. Python 3.13 and internet required. |
| OpenSubtitles or SubSource | Explicit manual keyed mode in the launcher or registered Companion helper | [Missing key and refusal tests](../evidence/sources-081.txt). No live key or quota validation. |
| Authorized ordinary HTML video | Activate Companion on the player tab and select Follow | [Chromium](../evidence/companion-chrome-081.txt) and [Edge](../evidence/companion-msedge-081.txt). Covers same-origin frames, open components, a single active player, seek and rate changes. No cross-origin access. |
| Restricted service, protected video, inaccessible player or ambiguous clock | Use an authorized independent subtitle and the manual clock, where allowed | [Blocked attachment tests](../evidence/rights-081.txt). No access to the site, protected tracks or playback controls. Reset after ads, seeks or an episode change. |
| Browser extensions outside Chromium and Edge | Local files through a compatible browser | Earlier Firefox experiments do not qualify this Companion version. |

None of the manual routes can suppress captions shown by a different application. NoSpoil cannot guarantee an edition match, every movie or every streaming service. The [permission guide](companion.md) covers revocation and removal.
