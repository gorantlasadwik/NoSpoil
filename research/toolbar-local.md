## Windows playback fallback after v0.8.3

[Current setup](../docs/clock.md) · [Test coverage](../STATUS.md). Older instructions below apply to earlier local builds.

The [subtitle-sync-for-netflix source](https://raw.githubusercontent.com/parryd/subtitle-sync-for-netflix/main/content.js) reads the video element when playback updates and applies the user's offset. [VideoSync](https://raw.githubusercontent.com/rileylitchfield/VideoSync/main/content.js) tracks current position and pause state separately. Their dependence on direct video access means neither implementation meets NoSpoil's independent companion requirement for these services. No third-party source was incorporated.

The extension sends the tab caption only to its registered local helper. The helper first matches Windows media sessions. If no usable session has been selected, it can match the exact document title inside a visible Chrome or Edge window from the requested browser. Windows UI Automation supplies visible button labels and slider values. The helper does not activate controls. It accepts one unambiguous English play/pause action, and uses a slider only with an elapsed/total time pair or a named seconds scale. It refuses to interpret a percentage as seconds. Only timing and state travel back. No extra manifest permissions, site scripts, audio recording, images or page-text logs.

A slider can be rounded, hidden or stale. An early native HTML range fixture stayed at 3.9 seconds through a seek to 9. Its programmatic value and Windows accessibility value diverged. A changing ARIA slider exposed the new position. The companion now drops a playing timeline if it remains unchanged for over 1.7 seconds. A stale value during pause may still need manual correction. A single button cannot tell us the absolute time, speed, buffering or ad position. Estimated mode is labeled explicitly. After missing controls the companion stops or waits for a measured clock. A title match cannot distinguish two different videos with identical metadata in the same tab.

## Resume here · Windows auto-sync after v0.8.3

[Setup](../docs/clock.md) · [Browser to native host proof](../docs/proofs/clock-roundtrip.txt). The local package is build/NoSpoil-sync-local.zip under the Git checkout. GitHub v0.8.3 is unchanged. The older checkpoints below describe earlier builds.

**Use** — Load the extracted companion folder. Run the Windows setup command shown by the extension from its clock folder once per browser. Enable Auto-sync when subtitles load once. A local SRT or VTT or a permitted search result triggers the connection. Only the opt-in flag is remembered. The bundled Windows edition declares native messaging at install time. Standard Companion requests it separately. Turn off the checkbox to disable automatic connection.

**Verification** — Chrome-family Chromium and Edge each passed all 18 URL variants across 12 service families using an intercepted local player with a silent soundtrack. The installed helper read a real Windows media session. The real browser extension followed playback, pause, seek and 1.5× resume using only SRT. The final run registered both browsers with one extension ID to check browser selection. Registration was temporary and both registry keys were removed. Reproduce with python tools/clock_roundtrip.py --dual after building the bundle. No subscription playback was tested.

**Remaining** — Sync uses the published playback position. It does not measure speech on restricted sites. Windows may lack a reliable title, timeline or distinction between tabs, and the SRT must match the movie edition. Automatic live audio adjustment is separately opt-in only on authorized ordinary players. Keep subscription-site tests stopped. The next independent work is checking real-world title variations and buffering, edition mismatches and local authorized audio quality. No production or 95% claim.

| Package | SHA-256 |
| --- | --- |
| NoSpoil-sync-local.zip | `4418192cb052808f2bd8f32a5a02bfe6fea62f0e07b725413881a8c490a87083` |
| NoSpoil-clock-local.zip | `c0a74c307fd1b16e25ed4e7f79f8389632b9779f8996c321980d0e892f362f9b` |
| NoSpoil-companion-local.zip | `ea08e8bf51693b38a58f379448ec0e1268947926d31b9cc76f59e36bc5e80c50` |
| NoSpoil-embed-local.pyz | `67d332f02dbada33b29655dd2dc1a20614ca9600f8aaae198fc6f856eb409aa4` |
| NoSpoil-desktop-local.zip | `28100392a9386d42dfbccd6c81a6b3159be008068ebf7686f52d42df17b3c9f2` |
| NoSpoil-extension-local.zip | `f5e1daa41980806b643a15b23c8ef3f4339d152f84e7989344fb991af04d8e14` |

## Local sync checkpoint after v0.8.3 · 2 January 2027

[Setup](../docs/clock.md) · [Focused checks](../docs/proofs/sync-local.txt). Use build/NoSpoil-sync-local.zip in the Git checkout. The release is unchanged. The optional Windows helper is packaged but not registered. The YouTube embed and Companion share a local WAV worker for delay and drift. On Windows, Follow playback is opt-in and needs a unique matching browser session with usable timing. It does not capture audio from the twelve sites. Use a matching local WAV for automatic audio correction.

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

# NoSpoil Companion • local player and subtitle trials • 1 January 2027

**Local test package** `build/NoSpoil-companion-local.zip` • SHA-256 `2ded90912348f25d8797db2072272b19c931f65f9682b515fca71d52806bc756`. The folder `build/companion-local` has the same bytes. Main stayed at 7b2d16e. No publication or release qualification. Use a separate test profile. [Quick start](../docs/companion-local.md) • [Provider decisions](companion-platforms-local.md) • [Gate ledger](../CHECKLIST.md).

The package digest above identifies the compact caption build. Its [focused tests](../docs/proofs/caption-box.txt) and [control cases before the popup size change](../docs/proofs/extra-control-rows.txt) are separate from the older matrix below. See STATUS.md for the verification scope.

## Additional in-player tests · 2 January 2027

Read the [placement matrix and screenshots](../docs/streaming-services.md#actual-button-placement-on-authorized-players). Three new test-only packages were fetched from npm, checked against their published SHA-512 integrity values and served locally. Restore them in research/lab/players-local with the pinned command below. All three package manifests identify the MIT license. No upstream code or video is included in the extension.

    npm pack --ignore-scripts artplayer@5.4.0 dplayer@1.27.1 xgplayer@3.0.28

From the Git root run the following against a single unchanged build.

    python tools/toolbar_players_test.py --layouts
    python tools/toolbar_players_test.py --libraries
    python tools/toolbar_players_test.py --live
    python tools/companion_dock_test.py --live

The [recorded failures](../docs/proofs/toolbar-incidents.txt) include the original 7dcc89f build missing all three added anchors. A general wrapper change broke the immediate Plyr trigger assertion in fullscreen and removal tests. Plyr now uses the trigger inside its existing control row, and the test opens and closes the actual Settings menu. ArtPlayer has a custom control. DPlayer needs the insertion outside its popup wrapper. The tested xgplayer layout has fullscreen only. A visual check also found padding behind empty captions. The new pixel test uses the same paused frame before display, while captions are visible and after hiding.

A concurrent package rebuild invalidated a digest check and an incomplete staging copy omitted research/challenge.py. Repeat only on the unchanged package from the full checkout. One earlier Edge run missed Media Chrome during fullscreen, and heavily concurrent trials also missed a shadow toolbar and a keyboard toggle. Retain those failures separately from the passing reruns. The evidence is local, version-specific and does not certify any subscription player.

## Twelve-service update · 2 January 2027

The [latest service matrix](../docs/streaming-services.md) separates public activation from movie title checks, catalog retrieval, browser menus and owner player tests. The latest evidence covers 18 controlled routes per browser and an 81-cue open-film lookup. The current digest table below supersedes the historical trial counts. No service-owned Settings placement has been verified.

## Owner controls and first-person answers · 1 January 2027

### Native player component

[The offline player and SDK](../docs/player-owner.md) use an actual HTML video and an owner-provided Settings button. Import `mountSettings` from `adapters/sdk.mjs` to integrate in an owned player. The component uses the same session scheduler as the reference adapter. It requires a matched edition, playback rate and approved track. It adds a native button directly before the supplied Settings element. This route needs no extension or service credentials. It does not attempt to discover other sites.

Tested the extracted ZIP in Chromium 156 and Edge 159. Tests used a local video and original English and Telugu caption fixture, rejected a wrong-duration track and an untrusted synthetic click, verified pixel bounds and DOM order, opened Settings, changed font size, played through a cue transition, sought both ways, switched fullscreen, checked Space, Escape and Enter, and removed the control on permission withdrawal, rate change, episode change or toolbar removal. A showing native track took priority. There were no HTTP requests. Six axe checks at 320, 768 and 1366 px reported no violations. This is a browser check with CSS preloading off for the local-file content security policy. No accessibility study participants were involved. [Chromium proof](../build/local-checks/chromium-native-player.png) · [Edge proof](../build/local-checks/edge-native-player.png) · [Run record](../build/local-checks/owner.txt).

The first run found a missing Settings element during Clear. The selection UI had also discarded the video filename too soon. Both were fixed and covered by the rerun. The service identifiers for YouTube, JioHotstar, Netflix, Prime Video, aha and ZEE5 still deny mounting. Direct controls on those actual services remain **0/6**. These tests do not represent commercial players. The service-specific browser menus, public documents, signed-out routing and standalone YouTube embed are separate results.

### Recovery after temporary access loss

The previous Edge failure demonstrated an action with an unavailable tab URL. The extension now explains how to reactivate it. On a fresh action the worker focuses the same controller and sends its tab number. A controller without access retries the browser grant check. No title, URL, transcript or search request is sent by the retry. No permission was added. The first attempt to mock a missing URL on a reloaded extension page failed to create that scenario. The new [test](../tools/toolbar_players_test.py) opens the actual controller before granting access and then activates the extension. Restoration passed in both browsers on an intercepted Prime Video route with no catalog requests. [Mini results](../build/action-checks/mini.txt). The signed-out document matrix passed twice on all six sites per browser.

### First-person answers

The [new checks](../tests/confession.mjs) include 25 authored dialogues in 17 languages and mixed English/Telugu, each as a single cue and as an adjacent pair. Against the preceding translations archive, all 50 expected answer spans were missed. Eight of 283 controls raised alerts when a previously disclosed identity declaration fell outside the 32-cue context. The new version found all 50 spans and flagged none of the controls. It requires an explicit plot question and compatible admission. It records normalized prior lines and admitted prompts only in local scan memory for that track. It keeps the shorter history for other context. This deliberately conservative approach can suppress a new speaker answering a previously resolved question. [Node log](../build/local-checks/dialogue.txt) · [Packaged worker](../build/action-checks/review.txt).

The packaged checks used a 42-cue interruption, exact phrase boundaries, negation and no automatic display. The earlier five misses stayed fixed. The 22 public translation inputs, including the four empty Persian blocks, and their controlled context checks passed again. The film has no independent labels. These results cannot qualify automatic edits or establish an overall completion percentage.

### Reproduction

Run `python tools/companion_local.py`, `python tools/embed_local.py` and `python tools/owner_local.py` in that order. The owner kit uses the desktop bundle's WebAssembly and dialogue worker. Run `node tests/confession.mjs`, `python tools/toolbar_players_test.py --review`, `python tools/toolbar_players_test.py --mini` and `python tools/owner_test.py` with the local Playwright setup. Use the earlier translations archive's languages.js as the optional Node comparison argument. Record fresh logs before running the verifier. The off-site permission decisions and previous test procedures below still apply.

## Local changes · 1 January 2027 · Settings labels, final roles and translation gaps

### Controls
On authorized players the subtitle button now recognizes more localized Settings labels and quality or shortcut suffixes, such as “Settings · 1080p HD (s)”. Chromium 156 and Edge 159 each replaced the gear 22 times. The checks covered the actual sibling relation, a projected owner slot, open shadow controls, ordinary fullscreen, cleanup and refusal on ambiguous metadata. See [placement log](../build/local-checks/dock-live.txt). The six requested streaming services still have zero verified in-player placements. The [service decision record](companion-platforms-local.md) explains why direct attachment remains off. Browser menus and public-page checks cannot establish real service playback.

**By line** in the floating controller is optional after a track loads. A unique fragment from a line already heard resets the independent clock to that cue, pauses it and hides captions. It never displays completions. Two-word fragments must match the complete line. Longer fragments need whole words or a minimum of four Chinese or Japanese characters. A repeated or unknown phrase leaves the current clock alone. Tests on six intercepted service routes in two browsers covered Telugu, English, Chinese, ambiguous phrases, no additional catalog traffic, cleared input and teardown after a title change. The user still aligns the external player manually. A single occurrence can belong to another edition. [Chromium example](../build/action-checks/chromium-mini.png) · [Mini checks](../build/action-checks/mini.txt).

### Recognition
The new [authored test](../tests/reverse.mjs) checks 24 lines in 17 languages plus mixed phrasing, with the family member before the revealing role. It also checks 147 negative cases, including repeat, question, protected speaker, overlap, translated family term and title-cased status. The preceding answers archive missed all 24 and raised seven alerts. The new detector highlighted all 24 final phrases with zero alerts in those checks. The packaged worker separately passed a four-language contrast with cross-language suppression. [Node record](../build/local-checks/dialogue.txt) · [Browser record](../build/action-checks/review.txt). This is development evidence. It cannot estimate precision, recall, timing or usability on new films. Original remains the default.

### Real subtitle file replay
The [Blender Foundation archive](https://download.blender.org/demo/movies/ToS/subtitles/) supplied 22 Tears of Steel files. There are 21 distinct byte sequences because the two Portuguese downloads matched. Their short timing arrows and the Norwegian UTF-16 file imported correctly. Both browsers originally rejected the Persian track at cue 49. It has four blank entries at 49–51 and 65. Recovery requires sequential numbering, valid ordered timestamps, interior gaps only, and at most one empty entry per ten blocks. It runs only after strict parsing fails. The viewer reports the gaps. The compatible display copy skips them with no retiming. All 22 original downloads were byte-identical after import and save in each browser. A separate attempt at nine Sintel project URLs returned HTTP 403. The approved catalog test separately retrieved a 32-cue Sintel file by title in both browsers.

The final replay counted 1,690 nonempty entries per browser including the identical Portuguese input. Local review completed with zero suggestions and zero HTTP requests. The translation files are multiple editions of one film and lack independent reveal labels. Zero alerts do not establish either correct abstention or sensitivity. [Aggregate results](../build/local-checks/translations.txt) · [Source digests and counts](../build/local-checks/translations.json). Caption files stay outside the proof bundle.

### Controlled follow-up and reruns

The packaged rules were separately called on **18 new authored sentences** across 17 languages plus mixed Telugu/English. For each distinct file, the test used preceding windows of 12 real cues ending at positions 12, 36 and 60. It appended a synthetic line six seconds later. Each line had a negated counterpart and a repetition check. Both browsers agreed on **1,134/1,134 exact role spans** and **0/2,268 control alerts**. These are repeated conditions across 63 subtitle windows, not 1,134 unique discoveries. The tests use no timed human labels or audio. The public film itself remains unscored.

Concurrent runs had three failures. Edge lost a temporary tab grant during Prime Video navigation, missed the Netflix item in an intercepted native menu check and left a Find dialog open after Escape. The public-page harness now waits for full document load, and the dialog test waits for the new iframe’s import control before pressing Escape. Two complete public-page runs, all 12 browser menu checks and all six package/browser lookup combinations passed after rerunning. The isolated native menu pass does not identify the cause of the earlier miss. Never grant permanent site access to compensate. An early dock run crossed a local package rebuild, so it was discarded and repeated against unchanged bytes. The harness now checks digest stability.

Run `python tools/dialogue_sources.py` once for these public files, then `python tools/dialogue_open_test.py` from the Git root with Playwright. The replay uses the packaged extension with networking disabled. For the synthetic cases run `node tests/import_safety.mjs` and `node tests/reverse.mjs`. The latter accepts the earlier answers archive’s languages.js as an optional comparison argument.

## Previous checkpoint · 1 January 2027 · Five repaired cases and live player evidence

### Recovery of the five missed reveals

The previous desktop archive was replayed first. Chrome and Edge reproduced 7/12 novel detections and zero alerts on 36 controls. With the current desktop package both reported **12/12** novel answers and **0/36** alerts on 24 ordinary and 12 repeated responses. The five new highlights match the original script boundaries exactly. Appending another disclosure left the previous decisions unchanged. Each check runs through the packaged worker with networking disabled. See [worker results](../build/local-checks/stress.txt), [candidate IDs](../build/dialogue-stress.json) and `tools/dialogue_stress.py`.

| Earlier miss | New highlight | Required evidence |
| --- | --- | --- |
| 3 | in the west wing. | The same action, object pronoun and a specific physical location |
| 4 | the notebook. | A recovery or discovery question and a matching artifact reply |
| 6 | glass slippers. | The purchase verb, matching speaker reference and a material-qualified item |
| 9 | an owl. | A question about an action followed by an explicit culprit role and animal |
| 11 | the ocean. | A matched depiction verb and a recognizable subject |

These are development examples. The implementation checks bounded language patterns and vocabulary. Ordinary dialogue can have the same form, and other verbs, answers, pronouns or inflections may be missed. This run measures neither human comprehension nor general film accuracy. Timings remain original.

The separate `tests/action_answers.mjs` set caught 20/20 and left 43 controls unflagged, including mismatched actors, prior mentions across scripts, figurative answers and negation. It also rejects protected cues, overlaps, late replies and repeats. Telugu noun-first replies use both start and end boundaries in the original string, preserving the following verb. Earlier code missed the exact highlight on all 20 and flagged two controls. Reproduce the earlier code by extracting `github/web/languages.js` from the previous outer `build/NoSpoil-Companion-family-handoff.zip` to `build/before-action.js`. The separate Companion action test verified six fresh English and Telugu answers and an earlier-mention veto on both browsers.

### Public-page checks for all six services

Two complete runs each exercised six actual public URLs in fresh Chromium and Edge profiles. All 12 checks per run selected the correct service via the extension toolbar, displayed the browser title route, and declined a direct attachment. The harness allows the top-level document and blocks subresources. It checks the extension panel only, without inspecting the site's DOM. These pages cannot prove playback or in-player controls. [First run](../build/local-checks/public.txt) · [Second run](../build/local-checks/public-confirm.txt).

The first Edge attempts intermittently lacked a ready action. The final harness waits for DOMContentLoaded and checks the extension's tab information. Both complete runs passed. This is limited evidence for startup timing. [ZEE5 terms](https://www.zee5.com/termsofuse) returned 403 in the public-page trial. The [official ZEE5 subtitle help article](https://helpcenter.zee5.com/portal/en/kb/articles/how-can-i-change-subtitle-language-or-switch-it-on-off) was reachable and used for the two complete tests. See the [earlier terms-page results](../build/local-checks/public-terms.txt). No authenticated playback, native toolbar grant or service-owned Settings button is claimed.

### Live YouTube embed trial

Run the separate [local embed viewer](../docs/youtube-local.md) with an authorized video and your own file. The [official IFrame API sample](https://developers.google.com/youtube/iframe_api_reference) played in both Chrome and Edge 159. A two-cue authored SRT switched at the four-second boundary, paused, resumed, hid captions and cleared on stop. The first sampled clock readings after the second cue appeared were 4.536 and 4.538 seconds. These are observations after a test wait, not a frame-accuracy measurement. No media or YouTube captions were downloaded. The separate controlled test checked seeks, frame isolation, source validation, stale clock loss, identity changes, malformed input, offset, narrow layout, spoiler warning, local Rust checks and English/Telugu highlights.

[Chrome view](../build/local-checks/youtube-chrome.png) · [Edge view](../build/local-checks/youtube-msedge.png) · [Raw test log](../build/local-checks/embed.txt). The sample screenshots are local evidence only. Keep them out of future public releases until their publication rights are reviewed.

### Accessibility and background recovery

The embed viewer's local page passed keyboard navigation, disclosure cancellation, focus return and axe-core at 320, 768 and 1366 CSS pixels in Chrome and Edge. Each scan reported 35 passes and zero violations. The cross-origin player itself was excluded. No human assistive technology test took place. [Accessibility log](../build/local-checks/embed-access.txt).

Chrome and Edge also ran the current desktop page offline with touch emulation at 390 and 844 px. Tests covered 64 px captions, fullscreen, directional and touch seek, and a critical memory-pressure notification while the browser page was frozen. The page resumed, sought to both sides of the approved split, restored Original and cleared the session on reload. The first harness used a page-only context which disallowed a second tab. Creating an explicit browser context enabled the background trial. [Browser emulation log](../build/local-checks/mobile.txt). No Android device was attached. Browser simulation cannot establish actual RAM exhaustion, OS sleep or TV hardware results.

### Additional commands from the Git root

```powershell
$env:PYTHONUTF8='1'
$env:PYTHONPATH=(Resolve-Path '../../research/lab/pw').Path
python tools/companion_local.py
python tools/embed_local.py
python build/NoSpoil-embed-local.pyz
```

The last command starts the viewer. Use a second terminal with the same environment for the following checks. The public-page test and the live portion of the embed test require the network. Omit `--live` for the controlled embed check alone. The other suite commands and test dependencies are documented below. Save the outputs under the matching filenames before running the local verifier.

```powershell
node tests/action_answers.mjs build/before-action.js
node tests/action_answers.mjs
python tools/dialogue_stress.py
python tools/toolbar_players_test.py --review
python tools/public_routes.py
python tools/embed_test.py --live
python tools/mobile.py --local
python tools/local_verify.py
```

## Settings slot and multilingual evaluation · 1 January 2027

### Exact placement on an authorized player

The site can put an empty, explicitly sized container directly before its own Settings button. NoSpoil checks that it belongs to the current video's ID and is a visible 32–72 px span or div in the lower half of this player's rectangle. The recommended size is 44 px. It will not replace other children. For a component, use the browser's normal named slot projection, even when the component has a closed shadow root. Provide this light DOM on the page the owner controls.

```html
<section>
  <video id="feature-film" playsinline></video>
  <owner-controls>
    <span slot="tools" data-nosp-slot-for="feature-film"
          style="display:flex;width:44px;height:44px"></span>
  </owner-controls>
</section>
```

The owner's toolbar contains `<slot name="tools"></slot>` immediately before Settings. The public span stays reachable without inspecting the private shadow tree. For a normal toolbar omit the component and slot attribute. Give every video a unique ID. The owner must supply an authorized playback surface, controls, caption rights and a usable clock. A page marker alone grants no access.

Chromium and Edge verified the adjacent edges within 1 CSS pixel, the original Settings handler, viewer-initiated ±0.5-second adjustments, occupied or mismatched slots, replacement and attribute removal. The initial test clicked the control while its menu was already open. The harness now closes it with Escape before the next scenario. See [Chromium](../build/local-checks/chromium-owner-slot.png), [Edge](../build/local-checks/edge-owner-slot.png) and `build/local-checks/dock-live.txt`. These are controlled player fixtures. YouTube, JioHotstar, Netflix, Prime Video, aha and ZEE5 still have no approved in-player path. Browser context menus, external title lookup and a manual clock are the separate routes. No authenticated service playback was tested.

### Language and failure analysis

The new `tests/family.mjs` adds 27 direct examples in 17 languages plus mixed input, both alone and after a question, ten additional English role answers and 212 controls. This is authored regression material used while developing the rules. The preceding checkpoint detected 8/64 and marked 21 controls. The current checkpoint detected 64/64 and marked none of the 212. The tests also check protected cues, prior family mentions, repeated lines, uncertainty and that flags do not carry a transcript or a timing edit. Before testing a fresh checkout, extract only `github/web/languages.js` from the outer `build/NoSpoil-Companion-clues-handoff.zip` as `build/before-family.js`. The raw per-language counters in `build/local-checks/dialogue.txt` cover the 54 paired and unpaired trials. The ten role probes and additional general negatives are reported in the totals.

The first native-script implementation missed a Korean inflected repeat. The revised veto checks Korean particles and endings. The original desktop UI assertion expected highlighting while the question was selected. The test now uses **Next flag** to open the actual answer. Seven packaged mixed and native examples passed in Chrome and Edge offline. A flag remains a review suggestion only.

At the earlier checkpoint, a different set in `research/challenge.py` stresses novel answers, repetition and ordinary replies. The local desktop package ran each scene alone and with another disclosure appended, using the real scan workers. The browsers agreed, earlier flags were unchanged and no network requests occurred. Initially 5/12 novel answers were detected. Role handling raised this to **7/12** with **0/24** ordinary and **0/12** prior-disclosure flags. This development set is no longer untouched. The five misses at that earlier checkpoint were IDs 3 (west wing), 4 (notebook), 6 (glass slippers), 9 (owl) and 11 (ocean). Some resemble ordinary replies with no plot context. Adding every answer to a dictionary would not establish that it gives away the scene. The current run above supersedes those metrics. The older logs remain in the family recovery archive.

### N04 experimental scores

Run `python research/availability.py` to regenerate `build/prefix-diagnostic.json`. Inference gets the prior line and a growing prefix. It never receives a future cue, script label, boundary or the full answer before it is observed. The evaluator uses scripted boundaries to read two scores, check whether appending a different ending affects earlier scores, and report a difference. For the 30 English author-intent items, ordinary answers are considered present in the prior line. Staged reveals become available at the end of the response. This is a **script proxy**. Actual listener probabilities remain null.

Five rotations each fit on nine work groups, choose two cutoffs on three other groups and evaluate on the remaining three. Each work's paired scenes stay together. On a separate stress set the decision is a majority vote across the five fits. For ordinary stress controls the evaluator uses the first two words as the prefix. These are small development sets with repeated language patterns, no independent viewer judgments and no speech inputs.

| Research model | Script hits / 15 | Brier score for script proxy | Broader hits / 12 | False alerts / 24 |
| --- | ---: | ---: | ---: | ---: |
| Prior only | 0 | 0.16212 | 0 | 0 |
| Prior and length | 12 | 0.07522 | 11 | 18 |
| Prior and prefix features | 12 | 0.04983 | 4 | 10 |

All three models had zero false alerts on the 15 scripted ordinary items. The prior-only model abstained on every fold. The two other models failed to generalize. Neither is bundled, no automatic timeline changes are enabled and N04 human calibration remains open. The research command prints PASS for protocol integrity, including the suffix checks. This does not qualify its predictions.

## Additional verification • adjacent controls and automatic clue review

### What was tested

Windows, January 1 2027. Real Vidstack 1.15.7, a local authorized video and its default controls passed the action test on both Chromium and Edge. NoSpoil anchors beside the entire settings menu, leaving the player's tooltip and button intact. The test clicks the original gear, checks that it opens and closes, then toggles NoSpoil via keyboard and checks seeking and teardown. Vidstack disabled the fixture text track. The harness verified that state and supplied a controlled SRT through the ordinary lookup path. Separate live catalog runs use a public film label. The player test does not represent service access.

An authorized page can mark an existing lower Settings button with `data-nosp-settings`. The marker adds no permissions. The bounded control search also locates buttons in separate open shadow components. A test replaced an ordinary settings button with a component, placed another Settings action in the header, confirmed the original click handler ran, entered fullscreen and then restored the original toolbar. The first fullscreen trial lacked foreground focus. The rerun explicitly focused the video tab. See `build/local-checks/dock-live.txt`.

Direct placement on the six requested commercial platforms remains unverified and off. The browser context menu, tab label and independent window are separate capabilities. The [platform research](companion-platforms-local.md) links the seven primary documents checked again for the six services. No real provider approval, player slot or subscription playback was available. The unmodified local extension still has no persistent host access. No provider controls were hidden.

### Dialogue review

The earlier package missed 34 of 34 new examples about hidden locations and code phrases. The revised rules flagged all 34 and left 76 ordinary or ambiguous cases unflagged, including prior disclosures, unknown answers, uncertainty, and hearing-access markers. Each positive test checks its highlight against the original string and refuses a protected copy. Paired examples also check overlap. This is authored development coverage. It provides no production accuracy estimate. See `tests/clues.mjs` and `build/local-checks/dialogue.txt`.

For selected English and mixed-language questions about evidence, motives or riddles, the automatic review now runs the same Rust engine used by the editor in its own local WebAssembly worker. A candidate needs matching word boundaries under two- and eight-cue context, a suitable setup, no conflicting earlier disclosure and an eligible text span. Additional direct rules cover selected secret phrases in English, Telugu, Hindi, Spanish, French, German, Chinese and Japanese. Hidden-location checks cover English and selected Telugu, Romanized Telugu and mixed questions. The first English rules missed the 14 added bilingual cases and flagged ordinary English idioms. The first mixed version reflagged six landmarks when the script or language switched. A shared list of names for 15 landmarks now vetoes previously mentioned answers within the last 32 cues. The packaged offline check includes a mixed-language location, then an English repeat of that location. It produced only the expected three flags in eight cues on all six browser and package combinations. This does not cover all languages or guarantee correct interpretation. No video, audio or transcript is sent to a model.

The combined review returned the expected five candidate IDs in a 12-cue fixture, including an evidence item, location, riddle, motive and secret. A separate prior-disclosure fixture suppressed an otherwise plausible answer. The viewer stayed on Original, future text was hidden, and an interrupted worker preserved the original track. The editor test captured the actual worker's callback before cancelling to replay a stale reply after the worker API changed. Desktop runs with 5,000 cues took 760 ms on Chrome 159 and 1,166 ms on Edge 159 in individual test runs. These are elapsed load-and-scan times, not p99 latency or hardware qualification. See `build/action-checks/review.txt` and `build/local-checks/offline-review.txt`.

The previous detection baseline is reproducible by extracting only `github/web/languages.js` from the preserved outer `build/NoSpoil-Companion-review-handoff.zip` into the Git root's `build/before-clues.js`. Run `node tests/clues.mjs build/before-clues.js` followed by `node tests/clues.mjs`. The offline tests and earlier suites below were rerun against the current packages. Vidstack, media-icons and media-captions are test-only fixtures. The test serves their version-pinned resources locally and does not ship them.

## Native browser menus and automatic dialogue review

Right-click a video or page on one of the six target services. If the browser provides its standard menu, select **Open NoSpoil for …**. A service can replace that menu. Use the browser toolbar or assign the extension action a shortcut if needed. The only new required permission is [contextMenus](https://developer.chrome.com/docs/extensions/reference/api/contextMenus). The [activeTab grant](https://developer.chrome.com/docs/extensions/develop/concepts/activeTab) is temporary. No standing host grants were added. The menu uses a service label and tab ID. Selecting it opens the controller without sending a title to catalogs. The extension does not read the context menu's media URL. Amazon support is scoped to selected video paths and regions.

The button beside Settings remains specific to authorized ordinary players. The extension does not install a button inside the six production streaming players. See [the provider decisions](companion-platforms-local.md). **Open mini player & find** is a separate user gesture. It authorizes a title search and opens a floating caption window. Set the independent clock from the player's displayed time. A pause, seek or ad break can put this clock out of sync. A tab change can require a new search.

| Area | Observations on the current ZIPs | Local evidence |
| --- | --- | --- |
| Native menus | Windows UI Automation located and invoked a real menu item in each isolated browser process on six controlled HTTPS video pages. 12/12 opened the correct title-only controller. All provider document requests were intercepted. Live service menus and subscriptions remain unverified. | `build/action-checks/menus.txt` |
| Mini player | All 12 service/browser pairs passed title mapping, CC, clock setting, offset, speed, detector completion and clear on episode change. Separate direct click and form submission checks on the YouTube fixture. | `build/action-checks/mini.txt`, `*-mini-*.png` at 468 × 264 |
| Windows minimize and fullscreen | Win32 confirmed the actual Companion window minimized and restored in Chromium and Edge. The floating clock progressed. The document reported visible during minimize. The separate stopped-frame simulation tests the hidden branch. Fullscreen on the video element removed the dock and exit restored it. | `build/action-checks/headed.txt` |
| Companion scan | A local worker checks each successfully loaded track. No flags, counts, timelines or future captions are shown to the viewer. Review opens a separate extension tab via a temporary same-origin channel. A warning protects the editor list. Clear cancels outstanding work. A transferred editor copy belongs to its own tab. Both browsers passed three expected cue IDs, cancel, highlights, return to viewer, original bytes, detector failure and no network during local review. | `build/action-checks/review.txt` |
| Detection | The existing question–answer checks now also cover some direct disclosures without a question. New rule prefixes cover English, Telugu, Spanish, French, German, Portuguese and Italian. Context uses up to 32 prior cues. Family terms include Telugu and Latin spellings. Names, ambiguity and inflection can still produce errors. No ASR score or timing is inferred. | `tests/declarations.mjs`, `build/local-checks/dialogue.txt` |
| Offline | Chrome 159 and Edge 159 ran the desktop editor offline with direct disclosures, custom rules, mixed-language highlights, forced-track protection, stale-job cancellation and 5,000 cues. No network or automatic marks. All 20 Rust tests passed. | `build/local-checks/offline-review.txt`, `rust.txt` |

On the 72 authored declaration examples, the previous detector missed all 20 positives. The first new implementation missed three and flagged four controls. I corrected Telugu emphatic suffixes, role phrases, prior names and ordinary descriptions. The final local rules found 20/20 and left 52/52 controls unflagged. These examples were used in development. They measure regression behavior only. The older suites still exercise 105 question–answer rule sets and 1,968 interface checks. This evidence cannot qualify a language, establish human comprehension or authorize automatic timing changes. Preserve the original track.

### Rebuild and additional checks

The local builder also creates `build/NoSpoil-desktop-local.zip` and `build/NoSpoil-extension-local.zip`, keeping the original offline permission set. These are the corresponding unpacked folders without the NoSpoil- prefix or .zip suffix. Use separate disposable profiles for testing. Two builds yielded the same three hashes.

| File | SHA-256 |
| --- | --- |
| NoSpoil-player-local.zip | `172dceb90b354ba75524cae205e64fbc7b7d9773b3be04cec24300ae1bfc1241` |
| NoSpoil-companion-local.zip | `2ded90912348f25d8797db2072272b19c931f65f9682b515fca71d52806bc756` |
| NoSpoil-desktop-local.zip | `eed10d76bfb4bfbb01c5196219faeba4d253e99716d4ba2de1b9838434f41ec3` |
| NoSpoil-extension-local.zip | `608b15bdae729a48bf29e1b5085439de3009c758960c11f87e679bbceb039ab9` |
| NoSpoil-embed-local.pyz | `04f991e0bcbeee193011f391c83a7ac20073b11f1e8787e41d5851ea1d05261d` |

Use the environment below first. Windows GUI checks additionally use comtypes and pywin32 on a desktop session. The menu and minimized-window checks target only browser processes launched by this harness. Run those tests sequentially.

```powershell
python tools/toolbar_players_test.py --menus
python tools/toolbar_players_test.py --mini
python tools/toolbar_players_test.py --pipeline --headed
python tools/toolbar_players_test.py --review
python tools/review07_ui.py --local
node tests/declarations.mjs --baseline
foreach ($test in Get-ChildItem tests/*.mjs) { node $test.FullName }
cargo test --locked --offline
```

## What someone watching a video gets

Click the toolbar action, choose a language and press **Follow & find** on a trusted, authorized player. It reads the current film or episode and prefers one readable, active or hidden caption track. A successful local read needs no external search. Otherwise the action allows searching the five public catalogs for a match. No movie entry is required when the metadata identifies a title. Display remains opt-in. Check the edition before showing. The original track and player stay in place. Reopening the action focuses the same controller.

The in-player button opens a menu for CC, half-second adjustment and removal. Escape returns to the button. Alt+O hides captions. A player can see caption text shown on its page. Use **Stop & clear** to remove the control and clear the search. To roll back, close the controller, remove the local copy and return to the existing profile. No published extension, project or model file needs replacing.

On the six services named below, **Search by tab title** uses the label supplied by the browser. NoSpoil cannot recover titles that the browser never receives. This mode uses an independent clock. Seeking, pausing, ads or changing episodes can require a restart. A public result can be missing, mistranslated or for a different cut. No automatic spoiler timing changes are enabled.

## Test matrix

Windows • Chromium 156.0.8078.4 and Edge 159.0.4402.78 • isolated headless profiles. The primary suite activates the packaged action using [Chrome's extension testing API](https://developer.chrome.com/blog/debug-extensions-puppeteer-devtools-agents) with a tab target after the background worker registers its listener. It checks the extracted bytes and manifest. No persistent site permissions or new content scripts. Separate lower-level fixtures grant isolated test origins in disposable copies only.

| Test surface | Result in both browsers | Raw local proof |
| --- | --- | --- |
| Vidstack 1.15.7 | Before Settings, preserving the original menu. Controlled catalog fallback for a disabled track. | `build/action-checks/*-vidstack.png` |
| Media Chrome 4.19.5 | Before the settings menu in a custom control bar | `build/action-checks/*-mediachrome.png` |
| Plyr 3.8.5 | Before Settings | `build/action-checks/*-plyr.png` |
| Shaka 5.4.0 | Before the overflow menu, including a fullscreen wrapper around a smaller video | `build/action-checks/*-shaka.png` |
| Video.js 8.24.2 | Before picture-in-picture where there is no unique gear | `build/action-checks/*-videojs.png` |
| All five local libraries | One accessible button, keyboard toggle twice, Escape, toolbar reuse, no remote requests with a readable track, seek and cleanup. Video remained paused at its chosen time. | `build/action-checks/hosts.txt` |
| YouTube, JioHotstar, Netflix, Prime Video, aha, ZEE5 | **Intercepted documents** with controlled browser labels. One click, no title typing, zero page script calls, automatic fixture SRT, clear on title change. No real service playback, account or provider integration. | `hosts.txt` plus 16 separate origin checks in `build/local-checks/rights.txt` |
| Public catalog via tab label | Live Sintel (2010) lookup and download. 32 cues, 2,275 bytes, end 629.8 s. SHA-256 fc23c5baef0bb082ce10b353abc8087a0ba34a9f8dfd8f68aca473fd01585c33. | `build/action-checks/hosts.txt` |
| Public catalog via video metadata | No typed title. Synthesized 720 s silent video, controlled Open Graph label. A different duration-ranked track loaded with 26 cues ending at 659.8 s. Review, show, playback, pause, rewind and popup close passed. This measures fetching and clock following only. | `build/action-checks/pipeline.txt` and `*-follow.png` |
| Mid-request episode switch | Resolved JSON-LD references across scripts. Held the S02E04 response, changed only episodeNumber to 5, delivered the old response after disconnect. No stale file, query, download or button. | `build/action-checks/pipeline.txt` |
| Floating clock | Headless minimize kept the controller visible. Simulated a hidden controller with its frame callbacks stopped. The independent floating window advanced over 1.2 s. The separate headed test above used actual OS window state. | `build/action-checks/pipeline.txt` |
| Extension removal mid-cue | Uninstalled just the disposable unpacked copy. After two seconds, zero dock nodes and no displayed caption. Original track, settings and playback worked. | `build/action-checks/removal.txt` |
| Accessibility and layout | axe-core 4.10.3 returned 40 passing checks and zero reported violations per panel at 535 and 320 px. Keyboard and accessibility tree tests on the players are separate. Human assistive technology trials remain open. | `build/action-checks/access.txt` and `*-panel-*.png` |
| Language and recovery | 42 branding strings including aliases, 10 localized episode cases including mixed Telugu and English, 22 localized or decorated gear replacements, ambiguous metadata refusal, native deference, authorization revoked mid-cue, three speeds, backward seeks, open shadow roots, same-origin frame, mismatched and damaged tracks. | `build/local-checks/dock-live.txt`, `chromium.txt`, `edge.txt` |
| Desktop, Local and Companion lookup | Current local desktop, Local extension and Companion packages. Intercepted and live runs. Commons result loaded, automatic TSDB search and import, consent reset and no private filename in requests. Network required for a fresh external result. | `build/local-checks/finder.txt` and `finder-live.txt` |

All library pages used controlled HTML with a local test video. They establish compatibility with the configurations tested. A commercial service may use entirely different controls even with the same library. No controls inside browser-owned video fullscreen UI, closed root, account-specific ad transitions or cross-origin player control is claimed.

## Failures resolved

* Chromium required a tab ID for the toolbar event and a ready worker. Browser startup with a page ID alone could miss the action. Removal needed a disposable extension installed via loadUnpacked.
* Media tests originally omitted byte-range responses. Serving ranges made nonzero seeks testable. Shaka needed separate wrapper and video geometry in fullscreen.
* A narrow screenshot showed clipped language text despite a clean automated accessibility result. The narrow row now stacks and tests require at least 140 px for the select.
* Access tests keep the extension CSP intact. The pipeline checks caption visibility with DOM assertions rather than string evaluation in a polling helper.

### Local Windows journey and private viewer checks

PowerShell 7.7, Chrome and Edge 159, 32-bit LibVLC 3.0.24. The first Windows PowerShell 5.1 child process could not load Get-FileHash. The harness now prefers pwsh when available. There is no hash bypass. The 5.1 fallback is unverified in this environment. The test installed the verified desktop 0.8.1 bundle into a new temporary directory, upgraded to the local package and checked installed files against each ZIP. Offline editor runs loaded the owned clip, checked future text, rejected a short interval, tested undo and redo, reopened the saved project, approved an edit and exported byte-identical subtitles from both browsers. Neither issued web requests. The actual browser export went to the VLC probe under a Telugu filename.

The first two full local runs after the owner-player changes matched the paused frame but failed after resuming. In the instrumented failure 19 new frames arrived, the 13,659 ms frame had no bright caption pixels and the 14,158 ms comparison also failed. Two isolated repeats with the prior seek sequence passed, so the underlying LibVLC behavior appears intermittent. Three isolated trials reasserting the saved position once immediately on resume passed. The revised probe uses that action, compares the same snapshot for reporting and validation, requires playback progress and verifies both snapshots after resuming. No image tolerance changed.

Two full Windows journeys passed after that change. The paused position remained 12,500 ms. Original pixels matched in 148 ms and 84 ms at 1.25×. Both delivered 17 frames before the first resumed check and matched the original again at 13,958 ms and 13,906 ms respectively. See [repeat trial](../build/local-checks/journey-confirm.txt). This is a tested LibVLC host procedure. The VLC Lua extension remains a separate lab feature. Rollback restored the 0.8.1 launcher and file hashes. Removal preserved an unrelated test file. See `build/local-checks/journey.txt` and `journey-*.png`. The probe uses LibVLC, without testing the standalone VLC application menus.

The [field protocol](viewer-protocol.md) records the open R01 and E01–E03 requirements. Chrome and Edge passed annotation, withdrawal, keyboard and offline form checks. The validator rejected 14 invalid inputs and suppressed small groups. All 19 Python quality checks passed. The actual plan contains 16 assigned slots, zero sessions, no estimates and no promotion. See `build/local-checks/study.txt`, `annotation.txt` and `quality.txt`.

## Reproduction from the Git root

Use the verified 0.8.1 archives in build, existing owned research/lab/demo.mp4, the local Playwright 1.66.1 environment, imageio-ffmpeg, Chromium build 1248 and installed Edge. The access check reads the existing axe-core 4.10.3 under research/lab/a11y/node_modules. Only the testing harness reads npm packages. The extension ships none of them. To restore missing player tarballs, run `npm pack --ignore-scripts plyr@3.8.5 video.js@8.24.2 shaka-player@5.4.0 media-chrome@4.19.5 vidstack@1.15.7 media-icons@1.1.5 media-captions@1.0.4` in research/lab/players-local. The test verifies each SHA-512 before serving resources.

```powershell
$env:PYTHONUTF8='1'
$env:PYTHONPATH=(Resolve-Path '../../research/lab/pw').Path
node --check web/companion/companion.js
node --check web/companion/open.js
python tools/companion_local.py
python tools/journey_local.py
python tools/dialogue_stress.py
python research/availability.py
node tests/family.mjs build/before-family.js
node tests/family.mjs
python tools/viewer_study_test.py
python tools/annotation_test.py
python tools/quality_tests.py
python research/viewer_study.py research/pilot-design.csv
python tools/toolbar_players_test.py --live
python tools/toolbar_players_test.py --pipeline --live
python tools/toolbar_players_test.py --access
python tools/toolbar_players_test.py --removal
python tools/companion_dock_test.py --live
python tools/companion_test.py --local
python tools/companion_test.py --local msedge
python tools/rights_test.py --local
python tools/finder_test.py --local
python tools/finder_test.py --local --live
python tools/evidence_index.py
git -c core.whitespace=cr-at-eol diff --check
```

The tests print results to stdout and write screenshots. Capture stdout in the matching local text files above to retain a fresh run. Omit --live to skip public catalog traffic. Catalog inventory and response times vary. Do not overwrite published archives or include logs containing personal information. For the G5 and G6 approval criteria consult the PRD sections 21 and 26. Current evidence does not establish 95% completion.

After capturing the named logs, run `python tools/local_verify.py` from the Git root. It checks exact package and worker bytes, the recorded digests and local matrix records. A fresh archive includes those logs.
