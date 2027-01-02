## Resume here · regular YouTube · 0.8.7

[Proof and commands](docs/proofs/watch-087-local.txt) · Unsigned installer in build/NoSpoilSetup.exe. [0.8.7 release](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.8.7).

Real YouTube extended startup stall passed on Chromium and Edge. Automatic recovery at 32.55 seconds was within 0.06 and 0.17 seconds respectively. Both imported 21 cues, captured speech and passed Settings, fullscreen and cleanup. NoSpoil now preserves hold time on a frozen clock and separates Telugu turns after quiet gaps. Both controlled browsers detected the English reveal after the Telugu recording. Ad pause and resume passed in controlled tests.

Open before Netflix — YouTube stalled again near one minute in the initial Chromium run. Verify sustained playback in an authorized session that plays beyond that point without the extension. No real ad appeared. Telugu accuracy remains 49/170 word edits and 16/41 exact on development audio. Independent conversational code-switching remains unverified. No Shorts.

## Previous · regular YouTube · 0.8.6 local only

[Proof and commands](docs/proofs/watch-086-local.txt) · Unsigned installer in build/NoSpoilSetup.exe. Latest published release remains 0.8.4.

Telugu 49/170 word edits and 16/41 exact on development audio. The helper checks whole English identity turns in Telugu mode. Controlled Telugu followed by synthetic English, extended buffering, same-page recovery, ad suspension, caption restoration and cleanup passed in Chromium and Edge. 45 text checks passed. The desktop stress suite caught 12/12 reveals with 0/36 false alerts.

Open before Netflix — real signed-out YouTube displayed a playback error after extended starvation at 65.09 seconds on both browsers and 58.93 on Chromium with --early. Captions and speech stayed suspended. No real ad appeared. Next verify in an authorized session with uninterrupted playback beyond one minute. Do not count player reset as recovery. Test independent spontaneous Telugu and intra-sentence switching. No Shorts.

## Previous · regular YouTube · 0.8.5 local only

[Proof and commands](docs/proofs/watch-085-local.txt) · Unsigned installer in build/NoSpoilSetup.exe. Latest published release remains 0.8.4.

Final Chromium watch test passed Settings placement, toggle, fullscreen, 21 transcript rows, speech and throttled seek recovery within 0.07 seconds without rewind. Chromium and Edge controlled tests passed multi-video ad transitions, player error recovery, language changes, English reveal and OpenSLR Telugu audio through browser capture. Telugu word errors fell from 75 to 58 of 170 with 13/41 exact. These are development recordings.

Remaining before Netflix or release: no real ad was served. Verify a naturally served break during authorized playback. Recheck extended starvation and Edge seeks on a session that plays beyond 60 seconds. YouTube returned a player error even in a separate extension-free Chromium control. The companion clears stale output and reports the error. Telugu still needs independent conversational and mixed speech validation. No 100% claim. Shorts excluded.

## Published · Regular YouTube v0.8.4

[GitHub release](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.8.4) · [Evidence](docs/proofs/watch-084.txt) · [Guide](docs/youtube-session.md). The 0.8.4 Windows installer and Companion ZIP are in build/release-084 under the Git checkout. This is a regular watch-page release. Shorts were excluded from the verification scope. Older build labels below are historical.

**Playback** — A real signed-out NASA watch page passed NS placement, click, fullscreen button containment, 21-row transcript import, speech processing and caption hold on Chromium and Edge. The throttled seek recovered directly on Edge. Chromium needed a seek back to the start before NoSpoil could resync. On the second NASA video, Chromium held captions during sustained throttling, but YouTube remained stalled and the recovery check timed out. No live ad appeared. Controlled ad detection and removal passed in both browsers.

**Language** — All 27 controlled Telugu and mixed-language text cases passed. Telugu mode now uses pinned IndicConformer in Windows Sync. On six short OpenSLR 66 recordings Whisper Tiny produced no Telugu script. IndicConformer produced Telugu in every case, but none was exact. Controlled English spoken reveal checks passed. User review remains necessary. The browser-only ZIP omits native speech models. No general accuracy or 95% claim.

**Next** — Verify naturally delivered ad transitions, exact fullscreen caption visibility across OS configurations and multilingual dialogue with real speech labels. Improve stalled-seek guidance without changing YouTube playback. See tools/te_watch_test.cjs, tools/te_watch_audio.py, tools/youtube_session_test.py --regular --voice and tools/youtube_public_test.py --regular. Run registration tests separately on a clean Windows test account. The v0.8.3 desktop editor is unchanged.

NoSpoilSetup-0.8.4.exe d8f86e7d77416fcfb5d32426500816dd05c34e4dfba1639446e9913276178106
NoSpoil-companion-0.8.4.zip dcb1c10f09cffe0f806fef7a5506a0bd69e5fc229cd916143b65deb89816b563

## Resume here · Live YouTube adapter and offline speech

[Setup](docs/youtube-session.md) · [Click, transcript and speech evidence](docs/proofs/youtube-adapter.txt). Source and proofs for main, no new release tag. GitHub v0.8.3 is an older package. Current unsigned Windows build under the Git checkout is build/NoSpoilSetup.exe. When upgrading, use the matching older installer to remove the prior helper first. The previous setup is retained locally as build/NoSpoilSetup-fe6ec00.exe.

**Actual playback** — The signed-out NASA watch page showed one working NS button beside Settings and imported all 21 visible transcript rows. The Shorts player hid Settings, so NS appeared beside More actions. Playable audio produced local Whisper results in both. No native CC lines were exposed. Enabling the transcript option opened the same Short in standard watch view and imported all 13 rows with estimated end times. The watch and native Shorts controls and offline speech passed in both Chromium and Edge. The optional same-tab switch was tested in Chromium.

**Voice** — The Windows Sync installer includes pinned whisper.cpp and the multilingual Tiny model. Audio is opt-in for each video and processed locally in short memory buffers. Both Chromium and Edge recognized a known synthesized question and answer and raised a spoken reveal warning. The signed-out Short also exercised a synthetic caption marker over real playback. This is functional evidence, not accuracy validation on movie dialogue. No test dialogue was saved from YouTube.

**Remaining** — The adapter depends on visible player controls, transcript availability, locale and authorization. A watch-view switch can restart playback. The model can miss or invent text, especially on music, overlapping or mixed-language speech. Real ad transitions remain unverified. Do not claim 100% reliability, production accuracy or unconditional capture. The previous eleven services are unchanged. See the setup guide for pinned build dependencies. Older local-only notes below are historical.

| Local file | SHA-256 |
| --- | --- |
| NoSpoilSetup.exe | `09264f219e30fedfc35b8db156e86138b278c3a70df2bdc852423ab5e9b6d2da` |
| NoSpoil-companion-local.zip | `b69daf54923d272975a925722562f795aacbae626acc4fcf5fed4624ee44ab6a` |
| NoSpoil-sync-local.zip | `7de9e306f972c9d78685e7cbb6193d2cf067561075f10d1e34b0834b7b2f725a` |
| NoSpoil-clock-local.zip | `1a39b3486da83918c01bdcb970373f550f9b4b9c2bb70b290d9246e52c694e80` |

## Resume here · YouTube watch and Shorts after v0.8.3

[Usage](docs/youtube-session.md) · [Evidence](docs/proofs/youtube-session.txt). Local only. No publication or production claim. Use the unsigned build/NoSpoilSetup.exe under the Git checkout, or the standalone Companion ZIP. Keep the old build/NoSpoilSetup-f05eac1.exe for uninstalling the previous setup.

**Authorized video** — Expand Connect this YouTube video or Short. Grant current-video permission and optionally local audio analysis, then connect. NS mounts before Settings or at an available Shorts action. Track import uses exposed timed cues. Visible CC can be reviewed live when no full track exists. Audio checks pair local dialogue flags with level measurements. Spoken text requires compatible on-device recognition. The companion holds its own captions during detected ads, seeks and buffering. Crossing to a new video ends authorization.

**Checks** — Chromium and Edge passed controlled watch and active Shorts tests including button placement and remount, caption import, live CC, quiet audio onset, ad and buffer holds, 1.5× playback and cleanup. The independent clock passed real pause, caption, seek and resume checks on Tears of Steel and two public Shorts in both Chromium and Edge. The first Chromium Shorts run rejected a three-minute test SRT. Both passed with 30 seconds of markers. No product guard was relaxed.

**Open** — Verify the authorized adapter on a permitted production watch page and Short. No permission to change controls or analyze audio was assumed on public videos. Test actual ad transitions, Shorts layouts without Settings, local speech packs and multilingual precision. No universal full-caption download or validated speech-based spoiler suppression. Standard watch and Shorts checks use the separate Windows clock. The other 11 service families retain the previous implementation. Rebuild with tools/companion_local.py, tools/sync_bundle.py and tools/clock_setup.py after building the helper. The registration tests must run separately.

| Package | SHA-256 |
| --- | --- |
| NoSpoilSetup.exe | `97ebc7f812a68e3a792c786c21f65495b3da5d10a464b85c28708bc73d409940` |
| NoSpoil-companion-local.zip | `c186cb18e34e020947846ef1c37eddd884bc43b02e0d7e17faa5d51c8001aa5b` |
| NoSpoil-sync-local.zip | `946e31f2cf5b48c40452b8cc7d7b1ffe4a34a03b93c7e2a0d2f5a55d3d55b900` |
| NoSpoil-desktop-local.zip | `a971afeb8d5c14a505390fa51ead75adccee9fca99617925a30370a44804ee3b` |
| NoSpoil-extension-local.zip | `78b280e308075da834483cb0f6c9d58b3f0bd3d083b586914798e336a75dcf99` |

## Resume here · Windows playback fallback after v0.8.3

[Install](docs/clock.md) · [Public proof](docs/proofs/control-public.txt) · [Controlled checks](docs/proofs/control-routes.txt) · [GitHub comparison and limitations](research/toolbar-local.md). All changes remain local. Earlier checkpoints below describe older builds.

**Use** — Open the unsigned build/NoSpoilSetup.exe in the Git checkout. Click Install, then Copy folder path and use Load unpacked once in Chrome or Edge developer mode. If upgrading the immediately preceding setup, close NoSpoil and use build/NoSpoilSetup-78a773f.exe to remove that installation first. Open NoSpoil on the selected video tab and load an SRT or VTT or an authorized search result. Switch off Auto-sync to opt out. No commands or audio files.

**Behavior** — All 12 service families try Windows media timing first. Without a usable session, the helper can follow a visible, uniquely matched browser window via Windows accessibility. An accessible timeline supplies position and seeks. With only Play and Pause, Estimated mode counts from connection at 1×. Enter the current seconds and choose Match position to correct it, including after seeks. Keep the player controls visible. No additional extension permissions or site injection.

**Verified** — Signed-out Netflix preview in Chromium and Edge advanced, held the expected test caption on pause and resumed in Estimated mode. The Netflix test pinned a synthetic reference at seven seconds. It did not establish absolute alignment. Real YouTube playback passed with a Windows session in Chromium and on two Edge videos after allowing the page to settle. Edge playback was intermittent. The first run advanced then timed out. An isolated retry detected a tab change and another lost the clock. All 36 no-session checks and all 36 media-session checks passed on 18 controlled URL variants across 12 service families, with temporary registrations removed. The other ten have no new production playback evidence.

**Remaining** — No access to the true time or speed on button-only players. Missing or localized controls, background tabs, duplicate controls, a stale slider and title changes can prevent following. The original input range published a stale accessibility value on seek. A changing ARIA seconds slider passed and a frozen playing slider now disconnects. Seek accuracy with stale paused controls remains unconfirmed. Next work is supporting more explicit localized timing formats and testing permitted providers with a real visible seek bar. Avoid inferring time from a percentage. Keep publication on hold. No production or 95% claim.

| Local file | SHA-256 |
| --- | --- |
| NoSpoilSetup.exe | `8344dafb5313907f973824986b93aa47ced7d96e74c6ef03ddd2a9393b7942f0` |
| NoSpoil-sync-local.zip | `20ffdbfe9aaa6cb2725c9a6d51661c6965e62aad8feb0582c3675f06447cb9ac` |
| NoSpoil-clock-local.zip | `5fadb4c9c0639c1583a456991afc3da6effb37f15c4cf07117e118e1c0de7101` |
| NoSpoil-companion-local.zip | `a8496b3b37fbc790660592cb92b63a12b91b1dfdeec3262979f47c2920e57e5f` |
| NoSpoil-desktop-local.zip | `4664578148a7600423cabbdd1c3680b16dfbecffec552895dfec52f1830dd55b` |
| NoSpoil-extension-local.zip | `1a44f6fea83460b0489a724c5c5c4fa84dc3873726b9229756dbd9af08fa1b42` |

## Resume here · Windows setup and live playback after v0.8.3

[Setup](docs/clock.md) · [Live results](docs/proofs/setup-public.txt) · [Controlled checks](docs/proofs/setup-routes.txt). This work is local. GitHub v0.8.3 remains unchanged.

**Use** — Open build/NoSpoilSetup.exe under the Git checkout and click Install. It registers the helper for Chrome and Edge for this Windows account without administrator access. Click Copy folder path. In the browser, open Manage extensions, enable Developer mode and select Load unpacked once. Paste the path. Windows Sync starts following the matching Windows media session when an SRT, VTT or permitted search result loads. No command, extension ID or audio file is needed. Auto-sync can be disabled and the choice persists. Use the same installer to remove the helper. The installer is unsigned.

**Verification** — The Windows form Install action, repeat installation, both browser registrations and removal passed. Three real signed-out YouTube videos passed in Chromium and Edge with numbered SRT markers. Playback advanced, pause held the right caption, a five-second seek moved the clock and resume worked. The API demo initially timed out with the keyboard. Clicking the visible Play control fixed the test in both browsers. All 36 controlled checks passed on 18 URL variants across the 12 service families, including 1.5× resume.

**Public coverage** — Netflix’s preview played but the helper could not match a Windows clock in either browser. A follow-up Edge check counted zero Edge Windows media sessions before launch and zero during the playing preview. JioHotstar, Prime Video, ZEE5, JioCinema, SonyLIV, Airtel Xstream Play, aha, hoichoi and Sun NXT opened Companion without an exposed playback control on the sampled signed-out pages. The MX Player detail URL failed and the homepage redirected to Prime Video. Only YouTube has confirmed public playback sync here. No subscription playback was tested.

**Resume** — For players without a Windows session, retain manual sync and look for a supported provider clock. Keep refusing ambiguous sessions. To reproduce on a clean Windows test account, build the bundle per docs/clock.md, then run tools/clock_public.py with Python for YouTube, --services for the other public pages and --edge --retry for the demo, Netflix and MX redirect. Run tools/clock_roundtrip.py --dual separately. Never run registration tests concurrently.

**Remaining** — Browser confirmation is still required for the unpacked extension. Windows can omit or delay the position or provide an ambiguous session. This tracks the player clock. It cannot correct the edition or infer word boundaries from protected audio. Keep manual timing available. No production or 95% claim. Older checkpoints describe previous builds.

| Package | SHA-256 |
| --- | --- |
| NoSpoilSetup.exe | `af8a0e8db347420240d4005131ef7d9774025bed40c0ce2991ed665e9de75edb` |
| NoSpoil-sync-local.zip | `4ba0803f1c126509cf67ba33c05cf3db613c914167d27e06df16cb53ddc8a98e` |
| NoSpoil-clock-local.zip | `3bc979366738058b4dc6f861f88164bd3a8ff4b31e2247ba114d7abf09923d92` |
| NoSpoil-companion-local.zip | `30cb343c8c85101e7e8df18762e300a8ee0a6d13fbf2c0d652b994067bf093b7` |
| NoSpoil-embed-local.pyz | `67d332f02dbada33b29655dd2dc1a20614ca9600f8aaae198fc6f856eb409aa4` |
| NoSpoil-desktop-local.zip | `64a821c2d047602e5ca1f327be2446aea8a5814670f9acfc7aba08de1b14a77c` |
| NoSpoil-extension-local.zip | `ef30f16dc8d0a52725da0492c302df5ddccc74cbb4514192f1cd9be84790e969` |

## Local sync checkpoint after v0.8.3 · 2 January 2027

[Setup](docs/clock.md) · [Focused checks](docs/proofs/sync-local.txt). Use build/NoSpoil-sync-local.zip in the Git checkout. The release is unchanged. The optional Windows helper is packaged but not registered. The YouTube embed and Companion share a local WAV worker for delay and drift. On Windows, Follow playback is opt-in and needs a unique matching browser session with usable timing. It does not capture audio from the twelve sites. Use a matching local WAV for automatic audio correction.

**Results** — Controlled YouTube playback passed in Chrome and Edge. 36 intercepted routes in Chromium and Edge used simulated native messages with real WAV and subtitle files. The Windows fixture separately verified native playing, speed and paused positions. The existing caption and recovery tests passed after fixing disclosure visibility and a test predicate. No real service playback, installed-host round trip or production qualification claimed. Next verify the full browser-to-helper path with owned local media and check different title formats. Do not restart paid-service testing. Use tools/clock_build.py, tools/companion_local.py, tools/embed_local.py and tools/sync_bundle.py for local builds. Rebuild v0.8.3 only from its tag.

| Local package | SHA-256 |
| --- | --- |
| NoSpoil-sync-local.zip | `9ab043f524d469fc6197eb83c59671700778d1335f55065db4bfc1c29ea5f47e` |
| NoSpoil-companion-local.zip | `04d7d0f5f9ba7dde2162d3194752eea2925c41573410b9369011727b0ed21c3f` |
| NoSpoil-clock-local.zip | `e54d35411fb15a2ec841a6dc8ebb9b9b7df74eb87f84f1d097ce35ad0d8955dd` |
| NoSpoil-embed-local.pyz | `67d332f02dbada33b29655dd2dc1a20614ca9600f8aaae198fc6f856eb409aa4` |
| NoSpoil-desktop-local.zip | `cf98fa00f491395ee68ddd76c9e167da6cd95f3f2c3a17b6e04bbb13c4d08d95` |
| NoSpoil-extension-local.zip | `b9a2e22c41e165a6cf7150e5a683b79a2cd5fc5e30a374fb10a96901dd37548e` |
| NoSpoil-player-local.zip | `172dceb90b354ba75524cae205e64fbc7b7d9773b3be04cec24300ae1bfc1241` |

## Resume from v0.8.3 · 2 January 2027

[GitHub release](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.8.3) · [Release notes](docs/release-083.md) · [Checksums](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.3/SHA256SUMS.txt) · [Caption tests](docs/proofs/caption-box.txt)

Published v0.8.3 from commit b5400ed and verified GitHub marked it latest. Downloaded all eight assets without sign-in and matched each byte for byte to the staged files. Work is paused by request. Work from main in the Git checkout at build/github. Release files are in build/release-083. This release includes the compact box, authorized audio comparison, subtitle restoration and all player and multilingual changes through ca4af87. Jobs remains 0.8.2 and the engine remains 0.8.0. The earlier unpublished workspace references below describe historical builds. Publication does not establish the 95% milestone.

**Verification** — Both extension manifests use 0.8.3. The packaging script verifies workspace hashes and checks that executable payloads match. Platform and adapter checks passed along with 423 evidence records. No new subscription-site tests. The source ZIP is the tagged Git snapshot. The release checksum file covers that archive and the six packages below.

| Package | SHA-256 |
| --- | --- |
| NoSpoil-companion-0.8.3.zip | `2c21b7832ca9ba6b39ad0ffe42a00683a6f0b062fcc254653b2b284143526230` |
| NoSpoil-desktop-0.8.3.zip | `354ebe4bb9015098ead640725be85277c732f31c26ce8a7fb18861cae31b5d91` |
| NoSpoil-embed-0.8.3.pyz | `04f991e0bcbeee193011f391c83a7ac20073b11f1e8787e41d5851ea1d05261d` |
| NoSpoil-extension-0.8.3.zip | `3c11eecd3cfd73bef5d26d8680252e080bc58cc9bde61a10a3d4fb155038cc39` |
| NoSpoil-jobs-0.8.2.zip | `9345b779ed85a7619f44894160b8bc44158ce5c567b3583b0fceb6a2d782cc1a` |
| NoSpoil-player-0.8.3.zip | `ab97f0f2b2dfae611da78a65f29b359c2587e8c1f08ab826f49affbab0a2baaa` |

**Next work** — Continue the independent caption workflow for the twelve services. Prioritize handling pauses, seeks and changing delays with authorized media. Keep testing local and focused after implementation. Do not restart subscription-site runs. Direct controls still need provider permission. Automatic spoiler retiming still needs independent validation. The 95% release gate remains open.

## 2 January 2027 · Compact captions and audio synchronization

**Current local build** — Load the unpacked build/companion-local folder in the Git checkout or extract build/NoSpoil-companion-local.zip. The extension opens at 470 × 488. Use the subtitle file picker, floating controls or opt-in search. On the twelve listed services turn off CC manually and synchronize the independent clock. No subscriptions or additional real-service runs are needed for the offline tests. The 12 browser identities remain separate from direct Settings integration (0/12). No 95% or production claim. No new GitHub release.

**Audio** — Compare a permitted 20–120 second 16-bit WAV excerpt at its start time, or use 40 seconds of normal-speed playback on a permitted same-origin ordinary video. Speech/silence is approximated by energy. Only a high, distinct match across both halves produces a suggested constant offset inside ±6 s. The viewer confirms it. This cannot resolve edits, variable drift or individual word timing. No protected audio access. The existing spoiler analysis remains review-only pending independent evidence.

**Switch** — An owner can install adapters/handoff.mjs on an authorized player. Enable inline controls, load the checked track and use the explicit switch. The owner keeps the original track loaded and restores it on interruption. Generic players keep their existing CC. The controller recognizes icon-only controls, nested rows, hidden duplicates and subtitle pickers. JioHotstar title cleanup covers the delayed Watch prefix.

**Verification** — See docs/proofs/caption-box.txt in the Git checkout. Local Chromium and Edge exercised a floating SRT, offset estimation, silence, restoration on Alt+O and a lost heartbeat. A WAV fixture did not seek. The corrected restoration check uses the seekable demo video. The audio fixture uses generated noise separated by silence. The 24 geometry checks, eight pixel checks and twelve new control-row cases ran on 329d6459 before the popup sizing change. The final popup build uses 2ded9091. Use python tools/toolbar_players_test.py --box or --layouts with the local lab assets. Do not claim the full historical matrix for these binaries. A previous concurrent mini-window lookup timed out and site runs were canceled at user request. Keep commercial tests stopped. The older 16 Node results predate the box. Focused platform and adapter checks passed during this build.

## 2 January 2027 · Player integration checkpoint

**Extension** — The new [placement tests](docs/streaming-services.md#actual-button-placement-on-authorized-players) cover three additional real player libraries. ArtPlayer 5.4.0 and DPlayer 1.27.1 passed beside Settings with zero gap in normal and fullscreen layouts. The xgplayer 3.0.28 test uses fullscreen. The prior five players retain their separate positions. Upper and vertical toolbars can link themselves to their video. All 24 geometry cases and eight pixel restoration checks passed on this package. The empty caption background is now hidden.

**Regressions** — Plyr needs placement inside its controls row, directly before the original trigger. Opening and closing that menu is now covered. An earlier Edge Media Chrome fullscreen failure and a shadow toolbar miss under concurrent tests are recorded in [the test notes](research/toolbar-local.md). The latest browser menu test retried Edge on JioHotstar. Do not rebuild a package under test. Use tools/local_verify.py and compare the five current hashes below.

**Verification** — The 54-check owner and toolbar run passed with the final Companion digest. Both layout runs, both full original library runs and both public movie lookups passed. The 16 Node files and 423 archived evidence records passed. Latest automated evidence is in docs/proofs in the Git checkout. Run python tools/local_verify.py after saving matching logs. The previous release and baseline records below are historical.

**Blocked** — [GitHub examples](research/extension-audit.md) illustrate multiple control rows and overlays. No new provider permissions were found. The 12 browser actions do not establish 12 direct player integrations. Player button qualification remains 0/12 under PRD T10. The next service-specific step is a documented permitted interface and authorized test player. No release or 95% claim.

## Earlier checkpoint · 2 January 2027 · Twelve streaming services

**Saved work** — Development branch work/player-multilingual after 0.8.2. Work in build/github from the parent workspace. No release or new tag. The release threshold is still open. [Streaming matrix](docs/streaming-services.md) · [GitHub review](research/extension-audit.md) · [Proofs](docs/proofs/).

**Browser support** — All twelve requested services have separate menu identities and independent caption controls. Both Chromium 156 and Edge 159 passed activation on 12 public pages, including help pages. The 18 controlled URL variants in each browser cover Shorts, youtu.be, JioHotstar, JioCinema, both Xstream domains and regional Amazon video. 36/36 native browser menus, 36/36 floating windows and 36/36 blocked direct attachments passed. An initial Edge Prime Video menu miss led to waiting for focus and allowing one logged menu retry. The final Edge run retried Netflix once. These checks do not establish in-player buttons. **0/12 service-owned Settings placements verified.**

**Movie title and subtitle search** — Eight live movie titles resolved in each browser. Two generic pages produced no query after correcting the JioCinema slogan error. ZEE5 movie and hoichoi About pages returned HTTP 403. Both help pages passed activation. Only the public JioHotstar movie-name field can substitute for an uninformative tab title. The [live public YouTube test](docs/proofs/open-film.txt) fetched and scanned 81 cues for Tears of Steel in each browser without typing a title or accessing the player. Never infer edition or synchronization from the name. The catalog path stays opt-in.

**Player and reveal work** — The authorized toolbar now follows in-place Settings changes, ambiguous controls and DOM replacement. The new multilingual continuity regression caught 50 duplicate role/identity alerts on efc07bd. After the fix all 62 authored positives were retained and 0/50 repeats triggered. All 16 Node files passed. This does not measure independent accuracy. Automatic retiming remains off. The installer now accepts the shared service table, recognizes older bundles and refuses incomplete new ones. Both isolated upgrade, VLC, rollback and removal runs passed after the initial package failure.

**Continue** — Run the commands in [the matrix](docs/streaming-services.md) and python tools/local_verify.py from the Git root. The five current hashes are in the table below. Keep main and releases unchanged until the target is supported by evidence. The outstanding work includes authorized provider interfaces, actual Settings placement and recovery tests on those players, independent human-labelled evaluation, real mixed-speech latency and G6 review. Do not extrapolate a completion percentage from fixture counts. All earlier six-service counts below describe prior runs.

### Latest checkpoint · 1 January 2027 · Owner player, admissions and grant recovery

**Keep the release hold.** Preserve the working tree and local recovery archives. No releases, tags or signing. The user wants a maximum of two future releases and none below 95% overall. No evidence supports a percentage above 95%. T08 and T12 remain scoped. The [acceptance ledger](./CHECKLIST.md) and PRD evaluation thresholds are authoritative. Do not convert case counts into project completion.

* **First check** — Run `python tools/local_verify.py` from the Git root. Verified the preceding translations handoff and all four preceding hashes before editing. The new package table below covers five local artifacts. The [report](./research/toolbar-local.md) records changes and how to reproduce them. Rebuild in order with `python tools/companion_local.py`, `python tools/embed_local.py` and `python tools/owner_local.py` before retesting. Use the existing Playwright environment.
* **G4 and G5** — [Offline player ZIP](./build/NoSpoil-player-local.zip) contains player.html, an ES module and the worker bundle. Extract the complete archive. The owner-mounted button is the immediate sibling before Settings. [Chromium](./build/local-checks/chromium-native-player.png) and [Edge](./build/local-checks/edge-native-player.png) passed playback, Telugu transition, two-way seeks, caption priority, fullscreen, gesture and withdrawal checks. All six axe layouts passed. [Integration guide](./docs/player-owner.md). The [six providers](./research/companion-platforms-local.md) still lack approvals for their live toolbars. **0/6 actual service Settings placements**. The two signed-out route matrices, six native browser menus in two browsers and separate YouTube embed passed again. A second toolbar click now restores a missing temporary grant without initiating a search.
* **G2 and G6** — New [first-person answers](./tests/confession.mjs) improved from 0/50 to 50/50 exact authored spans and from eight control alerts to 0/283. The 25 dialogues cover 17 languages plus mixed Telugu and English in two layouts. The full-track repeat filter operates on normalized prior lines and admitted prompts, with a risk of suppressing different speakers. [Browser evidence](./build/action-checks/review.txt) includes a 42-cue gap. The earlier five misses, real translation imports and synthetic suffix probes passed again. This remains review assistance. No automatic timing promotion.
* **VLC** — Two resumed-frame failures occurred despite correct paused frames. The updated LibVLC probe reasserts the saved position once on user resume and requires two advancing frame matches. Both full Windows workflows passed, including the new checks and rollback. Paused frame recovery measured 148 and 84 ms. [Run one](./build/local-checks/journey.txt) · [Run two](./build/local-checks/journey-confirm.txt). The probe does not certify the separate VLC Lua lab extension.
* **First open gate** — R01 viewer research has no consented observations. No new independent D01–03 corpus, E01–03 trials or host grants were available. Pilot results remain 0/16. Next verify participant consent and scene provenance per the [study protocol](./research/viewer-protocol.md) before ingesting responses. Check specific provider authorization before integration trials. Natural mixed speech, end-to-end live latency, physical devices and signed distribution remain open. Keep N04 disabled and Original selected.
* **Latest recovery** — Outer `build/NoSpoil-owner-and-admissions-handoff.zip` overlays clean 7b2d16e. Preserve earlier snapshots, private lab dependencies, participant materials and original PRD separately.

### Earlier checkpoint · 1 January 2027 · Local controls and multilingual review

**Release hold remains.** Resume in `build/github` at HEAD 7b2d16e. Run `python tools/local_verify.py` there first and keep the modified and untracked files. The previous answers handoff was verified before editing. No push, tag, signing, store action or release. The requirement ledger still records 10 local and 2 scoped acceptance results. No weighted PRD percentage is established. The earlier 75–80% estimate was subjective. An overall result above 95% is unproven.

* **G5** — Settings placement passed in both browsers with 22 localized or decorated labels on an authorized test player. Real player libraries and the owner-defined slot passed again. [Placement proof](./build/local-checks/chromium-owner-slot.png) · [Five players](./build/action-checks/hosts.txt). Six actual streaming service Settings placements remain **0/6**. The [six service decisions](./research/companion-platforms-local.md) require approved interfaces. Do not classify signed-out public documents, intercepted routes or independent controls as service playback.
* **Title lookup** — Both browsers fetched and parsed the 32-cue Sintel edition from a real catalog using the test tab title. [Mini controls](./build/action-checks/chromium-mini.png) support local clock recovery using a phrase already heard. Six intercepted routes in two browsers passed Telugu, Chinese, English, ambiguous-match refusal, no additional network and reset. Actual service clocks remain independent. [Instructions](./docs/companion-local.md).
* **G2 and G6** — [Reverse identity tests](./tests/reverse.mjs) improved from 0/24 to 24/24 revealing roles with exact spans and from seven alerts to zero on 147 authored controls. The original five misses remain fixed. [Scan logs](./build/local-checks/dialogue.txt). [Public file QA](./build/local-checks/translations.json) replayed 22 subtitle files for one film, 21 distinct, 1,690 nonempty cues per browser and zero suggestions. No HTTP during processing. Four empty Persian blocks reported and skipped for display. Original bytes verified for all files. No independent evidence of accuracy. Preserve the Original default.
* **Additional checks** — 18 new authored lines in 17 languages plus mixed Telugu and English, repeated across three real context windows from each of 21 distinct tracks. Both browsers agreed on 1,134 exact highlights and zero alerts on 2,268 negation and repeat checks. No independent labels or human timing. Edge previously missed one simulated menu, lost one temporary access grant during navigation and missed one Escape action. The full-load and frame-readiness checks passed on rerun, as did all 12 native browser menu checks. Root cause of the isolated menu miss remains uncertain.
* **First unmet requirement** — R01 still lacks consented viewer observations. The 16 pilot assignments remain empty. Independent scene labels, natural mixed speech, end-to-end live performance, user evaluation, host grants, representative physical devices and signing remain open. Keep the separate N04 model disabled. [Report, troubleshooting and commands](./research/toolbar-local.md) · [Gate ledger](./CHECKLIST.md). Before any release decision verify the pilot materials against the [study protocol](./research/viewer-protocol.md) and each specific provider grant against PRD §§20–21.

### Earlier checkpoint · 1 January 2027 · Recovered answers and live YouTube embed

**Resume in build/github** with `python tools/local_verify.py`. Original HEAD 7b2d16e and v0.8.2 remain unchanged. Preserve this working tree and the earlier recovery archives. The user requires no GitHub uploads before 95% overall evidence, with only two future releases. No upload. The approximate 75–80% engineering estimate is subjective. The [ledger](./CHECKLIST.md) records ten local and two scoped acceptance results, with T08 and T12 still scoped. The ledger has no weighted completion formula. Do not use test counts or this estimate to authorize release.

* **Fixed the five misses** — Chrome and Edge reproduced 7/12 on the previous desktop archive. Current packaged workers found all 12 and recovered the exact five expected phrases with zero alerts on 36 controls. Twenty additional English, Telugu and mixed highlights passed, with zero alerts on 43 additional controls. [Report](./research/toolbar-local.md). [Raw stress results](./build/local-checks/stress.txt). Authored material only. No automatic edits. Retain the new status of these five items over the earlier entry below.
* **Real playback** — Run `python build/NoSpoil-embed-local.pyz` for the [YouTube companion](./docs/youtube-local.md). The sample video played via Google's documented IFrame API. Chrome and Edge 159 displayed two local SRT cues, followed pause and resume, hid and cleared. [Chrome](./build/local-checks/youtube-chrome.png) and [Edge](./build/local-checks/youtube-msedge.png). The control is below the embed. Future suggestions require explicit confirmation. This is separate from watch-page support. Keep provider screenshots local.
* **Six provider actions** — Two full signed-out runs of `python tools/public_routes.py` activated Companion on real public help or terms pages for YouTube, JioHotstar, Netflix, Prime Video, aha and ZEE5 using Chromium and Edge. ZEE5 terms returned 403 so its public help page was tested. Edge initially missed a ready action. The harness now waits for document readiness and checks tab access. The extension selected the correct title-only route and declined direct attachment. No native Settings button on any of the six service players. The previous exact placement proof remains valid on authorized player fixtures only.
* **G6 emulation** — Keyboard and axe checks passed at 320, 768 and 1366 px in Chrome and Edge. Touch emulation, page freeze, critical memory-pressure notification, two-way seek and recovery passed in both. No attached Android device. Keep hardware qualification open. Run `python tools/mobile.py --local` and `python tools/embed_test.py` in the Playwright environment.
* **Next gates** — No evidence of provider grants. Keep §20–21 restrictions and the release hold. First open gate R01 requires actual participants. Next independent evaluation needs consented annotations and language-specific timing data for E01–E03. Retain the separately failed N04 prototype and tested development cases outside qualification. Natural mixed speech, end-to-end live latency, representative physical devices, signed distribution and production host recordings remain open.

### Previous checkpoint · 1 January 2027 · Settings placement and multilingual identity review

**Start here.** Work in `build/github`. HEAD 7b2d16e and v0.8.2 remain unchanged. Verified the earlier 92-entry handoff before editing. Run `python tools/local_verify.py` before changing files, then read the [results and reproduction steps](./research/toolbar-local.md). Keep changes local. No measured 95% PRD result, push, tag or release.

* **Player** — A player owner may now expose a reserved spot immediately beside Settings. It is tied to the video ID and can be projected into a closed toolbar without accessing the private component. [Chromium proof](./build/local-checks/chromium-owner-slot.png) and [Edge proof](./build/local-checks/edge-owner-slot.png). Tested exact adjacency, native Settings, offsets, replacement and withdrawal. The first click test closed an already open menu. The corrected test starts with Escape. This is distinct from the five-library regression suite.
* **Provider gap** — YouTube, Netflix, JioHotstar, Prime Video, aha and ZEE5 still lack an authorized host surface and evidence from actual playback. No extension script is enabled there. Browser-native menu and independent title lookup tests used intercepted pages only. [Provider decisions](./research/companion-platforms-local.md) and PRD sections 20–21 govern this path. To move it forward, verify a specific provider grant, use its approved interface, then exercise ads, protected playback, media changes, keyboard, teardown and original captions on the real authorized host. Site markup is never an authorization.
* **Multilingual review** — The earlier checkpoint missed 56/64 positive checks and fired on 21/212 controls in the extended family and role test. The revised rules passed all 276, including previous disclosures across scripts and localized nonanswers. Seven packaged UI cases passed offline in Chrome and Edge. The initial UI test selected the question instead of advancing to the answer. The editor still defaults to Original.
* **Detection history** — 7/12 in the family archive. Five earlier misses are fixed at this checkpoint.
* **N04** — `python research/availability.py` records a script-based estimate before and after each phrase on 30 paired English development items. The prefix model raised 10/24 false alerts on the stress set. Excluded from packages. Actual listener scores are absent. Human trials, independent timing, natural code switching, live latency, target devices, provider sign-off and signing still gate release. No helper can substitute for independent participants.
* **Package integrity** — Local digests are below. The verifier checks source, worker text, ZIP contents and logs. The Windows journey passed with PowerShell 7.7. Upgrade, rollback, removal and LibVLC restoration were tested in a temporary installation. Local proof files are under the Git root’s `build/action-checks` and `build/local-checks`. The previous outer `build/NoSpoil-Companion-clues-handoff.zip` contains the detector baseline. Preserve it.

### Earlier work • 1 January 2027 • Player placement, bilingual clues and study checks

* **First open research requirement** — R01 still needs consented interviews. The [field protocol](./research/viewer-protocol.md) covers interviewing, withdrawal, independent annotation and the scheduled pilot. E01–E03 tools passed disposable Chrome and Edge tests for consent, keyboard completion, incomplete responses, narrow layout, offline export, withdrawal and label conflicts. The validator rejected 14 invalid inputs. Real pilot sessions available **0 of 16**. No comprehension or disclosure effect can be estimated. No automatic promotion.
* **G2 / G6** — Local review combines language rules with Rust WebAssembly agreement across two and eight prior cues on selected plot questions. Added code phrases and hidden locations, including Telugu postpositions, Romanized Telugu and mixed answers. Repeated landmark mentions are suppressed across selected spellings and translations. New development checks caught 34/34 staged clues with 0/76 false alerts. The preceding review snapshot missed all 34. Results are authored checks only. Keep Original selected. Spontaneous speech, held-out calibration, recognition delay, independent labels and accessibility outcomes remain open.
* **G5** — Vidstack places NoSpoil beside the Settings menu on an authorized test player. See the [screenshot](./build/action-checks/chromium-vidstack.png) and [compatibility report](./research/toolbar-local.md). Tested the original gear and keyboard operation, open shadow toolbar replacement, native track fallback and removal. Five player libraries × two browsers. None of these fixtures are live service approvals. No direct player connection or playback clock on the six requested providers. Automatic online search requires consent and usable metadata. Local subtitle review works offline.
* **Next evidence** — Reproduce the [study and browser tests](./research/toolbar-local.md) after changes. The outstanding work requires real consented samples, authorized service interfaces, representative devices and release credentials. Do not turn authored fixtures into independent evaluation. Preserve the local publication hold.

### Current local packages and retained earlier checks

**Preserve the local working tree.** Main remains 7b2d16e and v0.8.2 remains 76692f5. No GitHub changes. The PRD has no verified 95% completion result. The original two-release restriction still applies. Both the modified and untracked files matter. Read [test matrix and all build commands](./research/toolbar-local.md), [quick start](./docs/companion-local.md), [service decisions](./research/companion-platforms-local.md) and [gate checklist](./CHECKLIST.md). All build paths below refer to the Git root unless marked outer.

* **G5 controls** — Native browser context menus for YouTube, JioHotstar, Netflix, Prime Video, aha and ZEE5. Windows UI Automation actually selected all 12 menu entries in Chromium 156 and Edge 159 on intercepted fixture pages. Each opened the correct title-only controller. New permission is contextMenus. No new persistent site access. The menu itself does not share the title. Open mini player & find starts user-authorized lookup and opens a separate floating window with manual time, speed, offset and CC. Tested six service labels in both browsers with no site scripts. Custom player menus may suppress the browser menu. Toolbar and configurable action shortcut remain available.
* **Native placement still outstanding for the six live services.** No service account playback or approval. Do not count a browser menu as a service-owned Settings button. Real Vidstack, Media Chrome, Shaka, Plyr and Video.js libraries passed the in-player button checks on owned pages in both browsers. Verified Windows minimize, restore, independent floating clock, video-element fullscreen removal and return, wrapper fullscreen, seeks and extension removal mid-cue. Headed minimized documents still reported visible. Simulated stopped animation frames separately.
* **G2 and G6** — Companion scans validated local, readable native and fetched tracks automatically on device. Future lines and counts stay out of the viewer. Review in editor passes a separate copy over a short-lived channel and requires confirmation before showing the list. Worker failure preserves the original. Added direct declarations in seven languages, Telugu and English mixing, prior-name and family checks. Baseline missed 20/20 new positives. Final development controls passed 20/20 positives and 52/52 ordinary examples. All existing Node suites, 20 Rust tests, 5,000-cue desktop worker checks, axe panel checks, live Commons and TSDB imports and 423 historical evidence entries passed. Authored regressions cannot qualify recognition or human timing. Automatic edits remain off.
* **Evidence** — `build/action-checks` contains menus.txt, mini.txt, headed.txt, review.txt, access.txt, pipeline.txt, removal.txt, hosts.txt and screenshots. `build/local-checks` includes dialogue.txt, rust.txt, offline-review.txt, finder tests, rights checks and Companion regressions. Controlled Sintel metadata yielded 32 cues via tab label and a 26-cue duration-ranked edition via synthetic video. No guarantee for hidden metadata, every catalog title or cut.
* **Recovery** — Outer `build/NoSpoil-Companion-translations-handoff.zip` contains the unpublished changes, four local packages, private test proof and verified 0.8.1 base ZIPs. Extract over a separate clean checkout of 7b2d16e. From the Git root use `python tools/companion_local.py`, `python tools/embed_local.py` and `python tools/local_verify.py`. The previous family archive retains the 7/12 baseline. Keep other snapshots and published packages intact. Lab dependencies, original PRD and private materials remain in the workspace. No release packager required.

| Local package in build | SHA-256 |
| --- | --- |
| NoSpoil-player-local.zip | `172dceb90b354ba75524cae205e64fbc7b7d9773b3be04cec24300ae1bfc1241` |
| NoSpoil-companion-local.zip | `2ded90912348f25d8797db2072272b19c931f65f9682b515fca71d52806bc756` |
| NoSpoil-desktop-local.zip | `eed10d76bfb4bfbb01c5196219faeba4d253e99716d4ba2de1b9838434f41ec3` |
| NoSpoil-extension-local.zip | `608b15bdae729a48bf29e1b5085439de3009c758960c11f87e679bbceb039ab9` |
| NoSpoil-embed-local.pyz | `04f991e0bcbeee193011f391c83a7ac20073b11f1e8787e41d5851ea1d05261d` |

### Next work in order

1. Verify these hashes and git status before changing the current work. Use the exact regression commands in the test matrix. The fresh local packages live beside the released archives. Keep published proofs and older recovery archives intact.
2. PRD §21, T06, T07, T10 and G5 — Verify real host-specific permissions, sanctioned clock and control surfaces before enabling direct playback integration. Check the native menu on permitted real services with custom menus, ads and SPA changes. Provider-side integration and platform sign-off remain unverified. Recheck OS and assistive technology behavior on the target devices. Avoid rerunning the whole G0 sweep.
3. R01, E01–E03 and G6 — Need independent viewers, accessibility participants and rights-cleared held-out timing annotations. Test untrained languages and spontaneous Telugu mixed speech on separate data. Live latency, low-end and mobile hardware, keyed catalogs, platform approvals and signing remain separate gates. Keep automatic timing unqualified and Original selected. Do not ask the owner to run routine tests.
4. Continue feasible work locally. No new tag, release, upload or store submission while the owner's hold applies.

**Windows desktop check** — Run `python tools/journey_local.py` from the Git root with the Playwright environment and PowerShell 7. The initial Windows PowerShell 5.1 subprocess could not resolve Get-FileHash. PowerShell 7.7 passed unchanged integrity checks. The verified desktop 0.8.1 ZIP installed in a fresh temporary folder and upgraded to the desktop hash above. Chrome and Edge exported identical SRT offline. LibVLC 3.0.24 displayed the export at 1.25×, sought backward, restored matching original pixels paused at 12,500 ms in 53 ms and retained them on resume. Rollback verified the older files and removal preserved unrelated data. Raw output and screenshots in `build/local-checks/journey*`. All ZIPs are local, unsigned and outside the release channel.

**Release hold from owner** — Keep changes local. No GitHub upload, push, tag, prerelease or release until at least 95% of the overall PRD is evidenced. Only two future releases requested, one at ≥95% and one at completion. The earlier ~70% was a rough estimate, not measured gate approval. Preserve the published v0.8.2 at 76692f5 and main at 7b2d16e. Do not overwrite 0.8.1 ZIPs. Existing release proof follows below.

**Workspace** — Work in `build/github` (public Git working tree). Parent two levels up retains private PRD, master log, fixtures and prior packages. Read `../../prd/NoSpoil-PRD.md` especially section 21, the original attachment in `Pasted text.txt`, CHECKLIST.md, docs/architecture.md, research/G0-2026-12-31.md, docs/compatibility.md and this handoff before changing code. Check actual uncommitted files with git status. No external sign-off inferred from test fixtures.

**Newest goal** — One visible NoSpoil control inside the bottom player toolbar immediately beside the Settings / HD gear, as in the owner's YouTube screenshot. No typing movie details. Detect film, release year or series SxxExx automatically from permitted metadata, use an eligible track first or find a suitable external SRT. Include popular Indian and international providers. Avoid sending browsing information before explicit sharing permission. An independent control window is only a fallback. The owner expects native placement and automatic recognition. No simulated test counts as a real service integration.

| Surface | What is available and what remains |
|---|---|
| YouTube | YT02 and watch-page terms apply separately. No embedding over YouTube controls. No approved watch-page modification. Browser menu, title and independent clock only. |
| JioHotstar / Hotstar India | No approved player interface. Browser menu and title route only. Ads and episode changes require resync. |
| Netflix | Terms restrict inserted code and collection. No player injection or access to protected tracks. Only a browser-supplied title after activation, if available. |
| Prime Video / Amazon | No authorized clock interface. Keep protected player access off. Browser menu and title route only. |
| aha and ZEE5 | Reviewed both terms. Title-only fixture checks passed. Native attachment remains off. |
| Other popular services | See research/companion-platforms-local.md for regional and international label coverage. A recognized service suffix does not prove metadata availability, an SRT or player support. |
| Ordinary authorized HTML players | Passed unique player selection, same-origin frame, open shadow root, native caption precedence, navigation and removal in controlled trials. Settings control and independent floating view passed in both controlled browsers. |

**Earlier toolbar work retained** — `web/companion/companion.js`, `companion.html` and `companion.css` add structured movie/episode metadata, a browser title action, optional player controls and a floating view. `tools/companion_local.py` builds a separate unpublished folder and ZIP from the verified 0.8.1 Companion archive. `docs/companion-local.md` is the local quick start. No store submission, credentials, new persistent host grants or model distribution. Do not run the old package.py over the release archives while modifying shared Companion files. Do not include user recordings, keys or private PRD in public evidence.

**Core regression subset from the Git root** in PowerShell

```powershell
$env:PYTHONUTF8='1'
$env:PYTHONPATH=(Resolve-Path '../../research/lab/pw').Path
git status -sb
node --check web/companion/companion.js
python tools/companion_local.py
python tools/companion_test.py --local
python tools/companion_test.py --local msedge
python tools/rights_test.py --local
```

**Initial checks** — System Playwright returned no browser object on a persistent context. Resolved using the existing isolated Playwright 1.66.1 directory above. Chromium 156 and Edge 159 passed existing playback, automatic search fixture, rollback to original, old tab, iframe, open shadow and six blocked-origin tests. The later placement and live search results above supplement the initial checks.

**Other open gates** — Original captions on by default. No automatic timing qualification. Preserve human R01 and E01–E03 requirements, independent authorized material, real target device testing, keyed provider tests, staff approvals and signing gates. No new request for the owner to run routine tests. Continue independent work even with external dependencies.

# NoSpoil Jobs 0.8.2

[Published release](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.8.2) · [Three-host CI](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53150350396) · [62 verified downloads](docs/DOWNLOADS.md) · [Rebuild](docs/rebuild-082.txt)

## 0.8.2 · 1 January 2027

T08 and PF04 improved on logical CPU 19. Three paced dense phrase runs returned the 256 scripted words each time. The earlier mode still failed with decoder_overrun. [Per-word measurement](evidence/release-082.json) · [Acoustic cases](evidence/phrase-adverse-082.json) · [Steps](docs/testing.md#reproduce-082).

On [71 Telugu recordings](evidence/phrase-te-082.json), the incremental preview had 32.43% word error and the original three-second phrase window had 36.76%. [Allowing 5.6 seconds for Telugu](evidence/windows-short-082.json) reduced that to 33.78%. On [172 other recordings](evidence/windows-extended-082.json), the three-second and 5.6-second phrase windows scored 26.37% and 23.92% respectively. These are unpaced read-speech tests on earlier development examples. Short segments can break words and lose context. Use a reviewed transcript for timing.

PF05 has a separate [accelerated two-hour sample](evidence/endurance-082.jsonl) with 144/144 targets, 336 forced cuts, 125,026,304 bytes peak sampled RSS and 3,608,576 bytes growth from input minute 15 to 120. The replay took 94.27 seconds. The earlier real-time trial only covers incremental decoding. T09 and PF06 include [worker cancellation](evidence/cancel-082.jsonl), [long-file output](evidence/film_test-082.txt), [pack installation](evidence/indic_test-082.txt), [batch jobs](evidence/workbench_test-082.txt) and [mixed numeric rollback](evidence/number-082.jsonl).

G6 remains open for independent timing annotations, audience and accessibility trials, authorized provider access, target hardware and signed distribution. Keep Original selected. No automatic timing, new platform grants or model changes.

# NoSpoil 0.8.1 · 1 January 2027

[0.8.1](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.8.1) is published at [commit 41bb2602a4](https://github.com/gorantlasadwik/NoSpoil/tree/41bb2602a46e02c037638d47e85244e029f91d40). [Release CI](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53136839083) passed on all three hosts. The [download audit](docs/DOWNLOADS.md) verified all six new files and all 50 earlier files.

[Reproduction](docs/testing.md#reproduce-081) · [Release report](evidence/release-081.json) · [Scope](docs/compatibility.md#081-playback-and-lookup) · [Open failures](evidence/incidents-081.md)

The desktop editor, Local and Companion can import an online subtitle after explicit sharing confirmation. The optional desktop launcher downloaded usable tracks from five public sources on both tested browsers. Direct browser-only lookup was verified on two sources. Ordinary authorized player tests cover same-origin frames and open components. No protected sites were enabled.

The new Jobs opening retry recovered the last missing mixed draft. There were 153 word errors over 748 words in 78 constructed examples. All 202 single-language controls were declined by mixed mode. The source-level release check confirms these counts. No automatic timing or unreviewed dialogue changes. Keep Original selected.

The [Windows endurance trial](evidence/endurance-081.json) recorded 72,000 packets, 31 stream rotations and all 144 expected targets in 120 minutes. Sampled RSS peaked at 137.52 MB and fell 0.87 MB from minute 15 to minute 120. The sparse replay met the processing and memory targets. P95 last-word commit delay was 3.20 seconds. No live promotion. [Raw observations](evidence/paced-120-081.jsonl) · [Build checks](evidence/rebuild-081.txt) · [Three-host application CI](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53127670962).

The remaining decisions require independent annotation and human E01–E03 results, physical device and accessibility trials, authorized service interfaces and live keyed access. The [research record](research/G0-2026-12-31.md) covers unresolved dependencies. The desktop packages are unsigned. The engine and Debian CLI remain 0.8.0.

# NoSpoil 0.8.0

## Tested on 1 January 2027

[0.8.0](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.8.0) is published at [commit bc2f3c4668](https://github.com/gorantlasadwik/NoSpoil/tree/bc2f3c466899ef8afb83096e1d47d8267d111ea8). [Release CI](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53123359999) passed on all three hosts. The [download audit](docs/DOWNLOADS.md) verified the eight new files and all 42 earlier files.

The [0.8.0 checks](CHECKLIST.md) cover stale-callback recovery in Edge and Chrome, 289 authored review cases, new mixed-speech checks and an opt-in delayed PCM preview. The [application CI](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53122909196) passed on Windows, Ubuntu and macOS. Install, upgrade, rollback, removal and reproducibility records are in the [evidence index](docs/EVIDENCE.md).

A mixed-language margin retry recovered four of five missing drafts in 78 prior splices. Word errors fell from 179 to 157 out of 748. One case remained unresolved. The five-minute live replay accepted 3,000 blocks with 15.41 ms maximum intake delay, while the last word in a commit could arrive 3.18 seconds late. Both improvements have [important limits](evidence/incidents-08.md).

Automatic detection flags review candidates. Keep Original selected. D01 and D02 still require rights-cleared independent annotations. E01 through E03 require a locked comparison and human studies before promotion. The new PCM route still needs extended low-end testing. Prior user research, language, access, device and service dependencies remain open. See the [reproduction steps](docs/testing.md#reproduce-080).

The [dense speech test](docs/testing.md#dense-speech-on-windows) found all 32 target words with normal scheduling. Final text could lag by five seconds. On one restricted CPU the queue filled and the preview stopped. Use offline drafts when latency matters.

## 0.7.0 archive

The local Windows edition and Linux CLI retain Original as the default. The [acceptance ledger](CHECKLIST.md) records each test route. The [change history](CHANGELOG.md) and [test evidence](evidence/) include earlier editions.

## Verified on 1 January 2027

[Version 0.7.0](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.7.0) was published at [commit 7652cfd4b1](https://github.com/gorantlasadwik/NoSpoil/tree/7652cfd4b1014afe2e4e836c87a17c9537d9b903). [Release CI](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53120142919) passed on all three hosts. The [download audit](docs/DOWNLOADS.md) verified the eight new files and all 34 previous files anonymously.

The [twelve scenario results](CHECKLIST.md) include the two remaining scoped tests. T08 completed 120-minute paced runs on Windows and a constrained Linux host. T12 covered install, upgrade from 0.6.0, rollback and removal. The [offline journey](evidence/journey-07.txt) and [LibVLC restoration](evidence/libvlc-07.txt) passed. Clean builds reproduced all four application ZIPs byte for byte. Separate test libraries verified Jellyfin and Plex subtitle indexing. The [verification guide](docs/testing.md) includes the commands and prerequisites for clean rebuilds, browser checks, speech benchmarks and player tests.

## Experimental and failed checks

The editor flags possible answers in 105 languages for review. The 225 authored cases pass after tuning. Paired Telugu recognition reduced word errors from 564 to 465 on 412 recordings. Mixed results use artificial splices. The [release measurements](evidence/release-07.json) retain the errors and abstentions. Of 31 publisher files, 30 parsed, including two with an explicit encoding choice. One malformed file was rejected. A shared Plex folder missed tracks. Maximum speech input lag reached 22.91 seconds. See [observed failures](evidence/incidents-07.md).

A post-release Edge playback check displayed the full line once. The unchanged repeat and all six observed runs passed. The [incident and controlled recovery test](docs/testing.md#post-release-playback-check) remain separate. The later stale callback regression is addressed in 0.8.0.

## Dependencies and next qualification step

Keep Original selected. Automatic retiming and live intervention remain disabled. The next step for accuracy qualification is to collect rights-cleared, unseen material with independent human annotations and adjudication. Participant research, accessibility and language review, physical device trials, service authorization and distribution approvals remain outstanding. No study result is inferred from software tests. See the [acceptance limits](docs/acceptance.md) and [evidence inventory](docs/EVIDENCE.md).
