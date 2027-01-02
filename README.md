# NoSpoil

**Read the line when it’s spoken.** NoSpoil helps subtitle editors find answers that appear on screen too early, split the cue at the spoken word and export a separate track. Viewers start with the original captions and can return to them with **Alt+O**.

[![Download 0.8.7](https://img.shields.io/badge/download-0.8.7-28715a)](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.8.7)
[![MIT license](https://img.shields.io/badge/license-MIT-42546e)](LICENSE)
[![Sponsor @gorantlasadwik](https://img.shields.io/badge/Sponsor-%40gorantlasadwik-db61a2?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/gorantlasadwik)
[![Engine checks](https://github.com/gorantlasadwik/NoSpoil/actions/workflows/check.yml/badge.svg)](https://github.com/gorantlasadwik/NoSpoil/actions/workflows/check.yml)

**[Install Windows Sync 0.8.7](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.7/NoSpoilSetup-0.8.7.exe)** · [Standalone Companion 0.8.7](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.7/NoSpoil-companion-0.8.7.zip) · [Offline editor and earlier downloads](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.8.3)

[Install](#install) · [Walkthrough](#walkthrough) · [Automatic lookup](#automatic-lookup) · [Detection results](#detection-results) · [Test evidence](#test-evidence) · [Build](#build) · [All releases](#all-releases)

## Regular YouTube in 0.8.7

On Windows x64, choose **Install**, copy the extension path, then use **Load unpacked** once from the Chrome or Edge extensions page with Developer mode enabled. This installer is unsigned. If upgrading a previous local helper, remove it with the matching older installer first. The separate Companion ZIP omits the Windows helper and speech models.

Open NoSpoil on a watch page. Choose **Telugu** for Telugu-led dialogue, including mixed English phrases. Enable audio review separately if authorized. Short identity exchanges can now trigger review when automatic captions omit the question mark. The local Telugu model still makes transcription errors. [Release notes](docs/release-087.md) and [test evidence](docs/proofs/watch-087-local.txt) cover the actual results.

### Player controls

[Connect an authorized watch page or Short](docs/youtube-session.md) to follow playback directly and review available captions. The optional NS button sits beside Settings when the player exposes that control. Shorts can show NS beside More actions. Windows Sync includes local IndicConformer and Whisper Tiny speech review with separate audio permission. The watch-page transcript fallback requires a readable transcript. [Live adapter results](docs/proofs/youtube-adapter.txt) distinguish YouTube captions, speech estimates and controlled test cues.

## Windows Sync

The [Windows installer](docs/clock.md) connects the helper to Chrome and Edge without terminal commands. Load the extension folder once. When subtitles load, Companion follows the matching Windows playback clock. Without a media session, it checks the matching browser window for visible playback controls through Windows accessibility. A usable timeline supports seeks. When only Play and Pause are available, the clock counts from connection at 1×. Use **Match position** after joining mid-video or seeking. No audio file is required. See the [public playback checks](docs/proofs/control-public.txt) and [controlled service tests](docs/proofs/control-routes.txt). This installer is separate from the 0.8.3 downloads.

## What changed in 0.8.3

**Floating captions.** Extract Companion, open the Chrome or Edge extensions page, enable Developer mode and choose **Load unpacked**. Select the folder containing `manifest.json`. Open NoSpoil on the video tab, choose **Open SRT / VTT** or opt in to **Search by tab title**, then select **Float captions**.

| Companion in Chromium | Companion in Edge |
| --- | --- |
| ![Compact subtitle controls in Chromium](docs/proofs/chromium-caption-box.png) | ![Compact subtitle controls in Edge](docs/proofs/edge-caption-box.png) |

**Streaming services.** The [12-service guide](docs/streaming-services.md) covers YouTube and Shorts, JioHotstar, Netflix, Prime Video, ZEE5, JioCinema, SonyLIV, Airtel Xstream Play, aha, hoichoi, Sun NXT and MX Player. These services use an independent caption window. Turn off the service’s CC manually, match the clock and resync after pauses, ads or seeks. Direct placement beside Settings remains unverified on these services.

**Audio sync.** Compare a permitted WAV excerpt with the subtitles or use 40 seconds of audio from an authorized same-origin player. Review the proposed offset before applying it. The [Chromium and Edge checks](docs/proofs/caption-box.txt) recovered delays of +1,200 ms and −700 ms on local fixtures and rejected silence. A fixed offset cannot correct changing drift.

**Player integration.** The [owner SDK](docs/player-owner.md) places a button next to Settings on an owned HTML player. Owners can enable a temporary subtitle switch that restores the original track on Alt+O or a lost connection. See [toolbar screenshots and measurements](docs/streaming-services.md#actual-button-placement-on-authorized-players).

[![NoSpoil beside Settings on the owned HTML player](docs/proofs/chromium-native-player.png)](docs/player-owner.md)

**Multilingual review.** The editor flags possible identity answers in 105 languages and now suppresses repeated alerts. Review suggestions before exporting. Automatic spoiler retiming stays off.

[Release notes](docs/release-083.md) · [Download verification](docs/DOWNLOADS.md) · [Test records](docs/proofs/) · [Extension audit](research/extension-audit.md) · [Project status](STATUS.md)

## A three-second spoiler

The [example track](fixtures/witness.srt) displays an entire sentence at 12.000 seconds. In the [reviewed project](fixtures/golden.json), the last two words are spoken at 15.100. One split keeps the first part readable and delays the answer by 3.1 seconds.

| Movie clock | Original | Reviewed |
| --- | --- | --- |
| 12.000 s | Whole sentence | “The only witness was” |
| 15.099 s | Whole sentence | “The only witness was” |
| 15.100 s | Whole sentence | “my sister.” |
| 17.200 s | Cue ends | Cue ends |

[Expected SRT](fixtures/expected.srt) · [Browser boundary log](evidence/player-boundary.txt) · [Windows export comparison](evidence/rebuild-07.txt) · [Linux comparison](evidence/linux.txt)

| Before the answer | At the answer |
| --- | --- |
| ![LibVLC before the split](evidence/vlc-setup-07.png) | ![LibVLC after the split](evidence/vlc-answer-07.png) |

These are frames from the synthetic playback check. [LibVLC log](evidence/libvlc-07.txt) · [Restored frame](evidence/vlc-restored-07.png) · [Public upgrade and rollback](evidence/journey-08.txt)

## What changed in 0.8.2

Jobs 0.8.2 adds **single-pass speech drafts** for slower processors. The desktop editor and both extensions retain their verified 0.8.1 bytes. The Rust engine remains 0.8.0.

### Slower processors

Use the [Jobs command](docs/offline/jobs-082.md) with `--delayed-preview --phrases` on an authorized PCM stream. This mode waits for a pause, buffers up to three seconds (5.6 for Telugu) before decoding and reports the delay. It sends no interim words. A forced cut may split a word. Without `--phrases`, Jobs continues to show the earlier incremental preview.

| Same 110-second English input on one logical CPU | Packets processed | Peak queue | Scripted words returned | Processing time / audio time |
|---|---:|---:|---:|---:|
| [Incremental repeat](evidence/normal19-082.json) | 181 of 1,100 | 20 of 20 | Stopped on timeout | Incomplete |
| [Single pass](evidence/phrases19-082.json) | 1,100 of 1,100 | 2 of 20 | 256 of 256 | 0.142 |
| [Single pass repeat](evidence/phrases19-repeat-082.json) | 1,100 of 1,100 | 2 of 20 | 256 of 256 | 0.148 |

The eight-word script repeats 32 times. [A third run](evidence/phrases19-final-082.json) checked the final package code. The maximum measured delay after any estimated word end was 1.13 seconds across the three phrase runs. In the separate packaged 25-second trial, maximum delay after the last word of a commit fell from [3.078 seconds](evidence/pipe-normal-082.json) to [0.459 seconds](evidence/pipe-phrases-082.json). Results depend on the pauses and the machine.

On [71 Telugu recordings](evidence/phrase-te-082.json), the incremental preview had 32.43% word error and the original three-second phrase window had 36.76%. [Allowing 5.6 seconds for Telugu](evidence/windows-short-082.json) reduced that to 33.78%. On [172 other recordings](evidence/windows-extended-082.json), the three-second and 5.6-second phrase windows scored 26.37% and 23.92% respectively. These are unpaced read-speech tests on earlier development examples. Short segments can break words and lose context. Use a reviewed transcript for timing.

[Release measurements](evidence/release-082.json) · [Reproduce the tests](docs/testing.md#reproduce-082) · [Accelerated two-hour input](evidence/endurance-082.jsonl) · [Earlier real-time two-hour trial](evidence/endurance-081.json)

## What changed in 0.8.1

**Find online** brings subtitle search into the desktop editor, Local and Companion. Use **Online lookup.cmd** from the extracted Windows package with Python 3.13 for the widest access. The optional launcher successfully downloaded subtitles from [all five public catalogs](evidence/catalog-live-081.txt) in Chromium and Edge. NoSpoil does not need the launcher for offline editing.

![Find subtitles online in the desktop editor](evidence/lookup-1280-081.png)

| Area | Measured behavior |
| --- | --- |
| Editor | [Direct browser access](evidence/online-081.txt) to Commons and The Subtitle DB. Search requires confirmation. The editor imports a track only after **Use in editor**. [Narrow layout](evidence/lookup-390-081.png) and [accessibility checks](evidence/lookup-axe-081.json). |
| Streaming video | Companion follows permitted ordinary HTML video, including open web components, same-origin frames and the only playing video on a multi-video page. It disconnects on a player replacement. [Chromium](evidence/companion-chrome-081.txt) · [Edge](evidence/companion-msedge-081.txt) · [restricted sites](evidence/rights-081.txt). For other players, match the manual clock to the speed and time. |
| Mixed speech | [78 prior splices](evidence/mixed-081.jsonl) gave 153 word errors over 748 words, down from 157 in 0.8.0 and 179 in 0.7.0. All five missing drafts from 0.7.0 were recovered. No mixed draft appeared in 60 prior single-language tests or [142 additional Telugu controls](evidence/controls-081.jsonl). One spoken number still produces eight word errors when scored against the written-out reference. [Two packaged workers and rollback](evidence/number-081.jsonl). |
| Playback | [Edge](evidence/playback-edge-081.json) and [Chrome](evidence/playback-loaded-081.json) each recorded 1,100 caption transitions with 20 ms p99 absolute error. The slowest measured seeks were 53.2 and 42.4 ms. [Clock recovery](evidence/clock-081.jsonl). |
| Recovery | [Windows install, VLC, export and rollback](evidence/journey-081.txt) · [Extension upgrades](evidence/extension-081.txt) · [Assembly checks](evidence/release-081.json). |

**[Two-hour Windows speech replay](evidence/endurance-081.json)** · All 72,000 packets were processed over 31 stream restarts, with 144 of 144 expected target words. Memory changed by −0.87 MB from minute 15 to 120. Last-word delay at p95 was 0.88 s for provisional text and 3.20 s for committed text. These are [sparse repeated inputs](evidence/paced-120-081.jsonl). A [dense replay](docs/dense-08.json) hit a five-second delay on this desktop and stopped under one CPU constraint. [Test methods](docs/testing.md#reproduce-081) · [Rebuild proof](evidence/rebuild-081.txt).

**Scope.** The editor can automatically flag a possible reveal for review. Automatic retiming has no independent qualification. Browser tests use authorized examples and real local playback. An external service can block tab access, deny an API call or provide no matching subtitle. [What works where](docs/compatibility.md) · [Reproduce these results](docs/testing.md#reproduce-081).

## What changed in 0.8.0

| Area | Tested result |
| --- | --- |
| Edge and Chrome | Stale callbacks no longer trigger a premature switch to Original in the [controlled replay](evidence/clock-08.jsonl). Each browser recorded 1,100 transitions with 20 ms p95 and p99 error. [Edge measurements](evidence/playback-edge-08.json) · [Chrome measurements](evidence/playback-loaded-08.json) |
| Telugu and English | The previous 78 splices went from 179 to 157 word errors on 748 words, or 23.93% to 20.99%. Missing drafts fell from five to one. No false mixed draft appeared in 60 single-language controls. Twenty extra splices had 28 errors in 200 words. [Per-clip results](evidence/mixed-08.jsonl) |
| Automatic review | Added title handling, role and family expressions, uncertainty checks and Telugu question forms. The [additional 64 cases](tests/context08.mjs) exposed 18 misses and 10 false alerts [before tuning](evidence/context-baseline-08.json). All 289 authored cases now pass. These scores cannot predict performance on new films. |
| Delayed live preview | A [25-second Jobs test](evidence/pipe-08.json) produced provisional text at 3.27 seconds and the first commit at 6.05 seconds. In the [five-minute preview replay](evidence/paced-08.jsonl), input delay peaked at 15.41 ms and committed text lagged by up to 3.18 seconds. The earlier buffered run had 557.28 ms peak intake delay. See [setup](docs/offline/README.md#delayed-speech-preview-and-language-review-in-080). |
| Installation | [Windows](evidence/journey-08.txt), [two extensions](evidence/extension-08.txt), [Jobs](evidence/workbench-08.txt) and the [Debian CLI](evidence/debian-08.txt) include upgrade, removal or recovery evidence. [Clean rebuild](evidence/rebuild-08.txt) |

**Limits.** The original Edge incident had no clock trace. The new test reproduces one cause of the symptom. Short speech tests use different CPU settings from the earlier two-hour trials. The preview can revise words and cannot anticipate dialogue. [Test details and unresolved failures](evidence/incidents-08.md) · [Release measurements](evidence/release-08.json)

The [dense speech test](docs/testing.md#dense-speech-on-windows) found all 32 target words with normal scheduling. Final text could lag by five seconds. On one restricted CPU the queue filled and the preview stopped. Use offline drafts when latency matters.

## Install

Download one package for the job you need. Windows archives are portable and unsigned. The offline editor needs a compatible browser and media decoder. No account, model download or local server is needed to edit a track.

| Download | Best for | Start here |
| --- | --- | --- |
| [Windows x64 desktop](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.3/NoSpoil-desktop-0.8.3.zip) | Editing local files, playback and CLI export | Extract the folder. Open `index.html` in Chrome or Edge, or run `NoSpoil.cmd`. |
| [Local extension](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.3/NoSpoil-extension-0.8.3.zip) | Keeping the editor in Chrome or Edge | Load the extracted folder unpacked. The extension requests no site access. |
| [Companion](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.3/NoSpoil-companion-0.8.3.zip) | Permitted video clocks and opt-in subtitle search | Load unpacked, open the toolbar action and follow the [permission guide](docs/streaming-services.md). |
| [Windows Jobs](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.3/NoSpoil-jobs-0.8.2.zip) | Batch work and optional local speech drafts | Install Python 3.13 and follow the [Jobs instructions](docs/offline/jobs-082.md). Weights are separate. |
| [Debian 13 amd64 CLI](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.0/nospoil-cli_0.8.0_amd64.deb) | Inspecting and exporting on Linux | Verify first, then run `sudo apt install ./nospoil-cli_0.8.0_amd64.deb`. |
| [Player SDK](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.3/NoSpoil-player-0.8.3.zip) | Owned HTML players | Extract and open player.html. See [integration instructions](docs/player-owner.md). |
| [Embed viewer](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.3/NoSpoil-embed-0.8.3.pyz) | Permitted YouTube embeds | Run `python NoSpoil-embed-0.8.3.pyz` and open the printed address. |
| [Source and test evidence](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.3/NoSpoil-source-and-evidence.zip) | Reviewing or rebuilding this version | Extract the archive and follow [Build](#build). |

All [eight v0.8.3 downloads](docs/DOWNLOADS.md) matched their staged copies byte for byte without sign-in. [Historical release CI](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53150350396) passed on all three hosts. See the [local package record](evidence/packages-082.txt).

**Verify downloads.** Get [SHA256SUMS.txt](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.3/SHA256SUMS.txt) from the same release. Compare the full hash before you open the file. A matching checksum checks integrity. The archives have no publisher signature.

```powershell
Get-FileHash .\NoSpoil-desktop-0.8.3.zip -Algorithm SHA256
Select-String -Path .\SHA256SUMS.txt -Pattern 'NoSpoil-desktop-0.8.3.zip'
```

For a browser extension, visit `chrome://extensions` or `edge://extensions`, enable Developer mode, choose **Load unpacked** and select the directory containing `manifest.json`. The two extensions are separate. Install only the one you need.

## Walkthrough

1. Open a local video and an SRT or WebVTT track. Check that the edition, audio and caption languages match. Keep forced and accessibility tracks protected. ASS and SSA support is limited to inspection.
2. Choose **Editor** when you are ready to see future dialogue. The automatic scan flags possible answers. Use **Next flag** to jump through the results or **Dismiss flag** to skip one.
3. Select a cue and the first word of the second part. Listen for that word and use the playhead or enter its absolute start time in seconds. Text alone cannot tell you the time.
4. **Compare A / B** and check names, speaker labels, punctuation and reading speed. Choose **Approve split** or **Keep source**. Lock reviewed decisions and save the project.
5. Switch to **Viewer** and choose **Conservative** to preview approved changes. **Alt+O** restores Original and clears the offset. Export to a new track. Keep the project and original together for later changes.

![NoSpoil 0.8.0 editor showing a Telugu identity answer, an empty timing field and a disabled approval button](evidence/editor-08.png)

This [browser test](tools/dialogue_ui.py) opens six original test cues in Telugu, Spanish and Japanese. The Telugu cue is flagged for review. The timestamp field stays empty and the protected cue cannot be approved.

For a name, add it to **Flag specific names or phrases** and select **Scan dialogue**. For a language or spelling outside the built-in rules, add a literal question word and answer opening under **Add a dialogue rule for any language**. Put uncertainty words in the exclusion field. Use **Mixed** for answers in a different language. The editor clears these entries when you leave. Recognized phrases are highlighted using original grapheme boundaries. An underline does not establish when someone spoke.

## Automatic lookup

**In the local editor**, open **Find online**, enter a title or IMDb ID and select a language. The source menu offers one provider or all five public catalogs. Confirm you may share the query. Choose **Search** to compare results or **Auto-fetch** to try exact matches. Confirm the release and select **Use in editor**. Closing the window clears the search. The editor will not infer or upload your local filename. Internet access is necessary to contact catalogs.

**If the browser refuses a download**, extract the Windows desktop ZIP into a private folder and run **Online lookup.cmd**. This optional Python 3.13 launcher starts a temporary server on this computer and opens the editor. Keep its URL private. Press Ctrl+C in the terminal to stop the helper. The default launcher excludes keyed requests. For OpenSubtitles or SubSource see the [opt-in instructions](docs/offline/README.md#find-subtitles-online). The standalone Local extension has no site or native messaging permission.

**Companion** checks a single readable, enabled track in the selected language first. For an authorized ordinary video, confirm permission, choose **Follow this tab**, select the language and enable **Automatically find captions**. This can immediately send the title and language to public catalogs. If the title is private, use local files.

When the track is missing, the extension ranks matches using available title, identifier, year and duration data and tries up to three candidates. Confirm the cut, episode, language, synchronization and permission to use the file before **Show captions**. A changed episode ends the session. **Stop & clear** ends tracking. Revoke optional host permissions under **Access and credits**.

| Source | Evidence and limits |
| --- | --- |
| [The Subtitle DB](https://thesubtitledb.org/) | Public title or IMDb lookup and SRT parse. Check release names and credits. |
| [Wikimedia Commons](https://commons.wikimedia.org/) | TimedText search and download. Check attribution and file history. |
| [Internet Archive](https://archive.org/) | Selected license metadata and file parsing. Confirm rights for the individual track. |
| [Blender Open Movies](https://durian.blender.org/wp-content/content/download.html) | Indexed examples include Sintel and Tears of Steel. |
| [NASA](https://images.nasa.gov/) | English captions can be WebVTT. |
| OpenSubtitles and SubSource | Optional keyed workflows. Live credentials and quota behavior remain unverified. Automatic search excludes keyed providers. |

[Publisher file test](evidence/caption-matrix-081.json) · Of 31 distinct Blender subtitle URLs, 28 parsed without an encoding choice and two more with a manually selected legacy encoding. The Persian track contained empty blocks starting at cue 49. The 30 files contained 1,855 parsed cues and generated no identity flags. There are no independent reveal labels for those files. Check spelling and edition yourself before using any converted copy. **Save original file** retains the original bytes for byte-based inputs. A compatible UTF-8 copy is a separate download.

[Live search and download log](evidence/companion-live-081.txt) · [Source evaluation](research/subtitle-sources.md) · [Companion manual](docs/streaming-services.md)

Coverage depends on the title, release, language, catalog permissions and availability. For restricted streaming hosts, use the independent manual clock. It needs realignment after seeks and ad breaks. NoSpoil cannot access protected tracks or prevent another player’s earlier captions. When no track is available, Jobs can draft one from an authorized local recording. [A sparse 91-minute trial](evidence/film-06.txt) produced 12 cues across 65 regions. The 61 silent or missed regions make manual checking essential.

## Detection results

The automatic scan covers identity answers with **105 language-specific rule sets**. There is also a repeated-phrase check and a first-mention watchlist for up to 32 terms in any script. English has an additional question-and-answer review workflow. Overlaps, earlier disclosures and protected formatting can suppress suggestions. The optional short-clip pause estimate accepts up to 180 seconds and 32 MiB.

| Experiment | Observed result | Evidence |
| --- | --- | --- |
| English false alerts | On 33 development cases, false alerts fell from 19 to 0 and correct word selections rose from 11 to 12. The rules were tuned against these cases. | [Before](evidence/precision-baseline.json) · [After](evidence/precision-revised.json) |
| Browser controls | Chrome and Edge each suppressed 45 English negatives. | [Browser log](evidence/dialogue_ui-07.txt) · [30-track replay](evidence/public-detection.txt) |
| Language rules | Constructed positive and prior-disclosure checks for every rule set, with six term checks. | [Tests](tests/dialogue.mjs) · [Output](evidence/dialogue-07.txt) |
| Scripted English exports | 15 positives, 15 ordinary examples, 15 verified exports and zero independent annotations. | [Scores](evidence/detection-score.json) · [Context](evidence/detection-context.json) |
| Speech routing | 73 configured routes. Model availability and quality vary by language. | [Inventory test](evidence/pack-languages.txt) · [Pack definitions](tools/speech-packs.json) |

### What the controls caught

The first [65 examples](tests/challenge07.mjs) exposed 16 misses among 27 intended reveals and 24 false alerts in 38 ordinary replies on [0.6.0](evidence/dialogue-baseline-07.json). Two further rounds each used 40 intended reveals and 40 ordinary answers. The [first run](evidence/transfer-first-07.jsonl) missed 3 and flagged 24 ordinary lines. The [next round](evidence/dialogue-new-07.jsonl) missed 4 and flagged 9 ordinary lines. The rules now check names, roles, uncertainty and the preceding 32 cues. A cross-language repetition check runs in Mixed mode.

The previous **225 authored cases** are now development regressions. [First retest](evidence/dialogue-revised-07.json) · [Second](evidence/transfer-revised-07.jsonl) · [Third](evidence/dialogue-new-revised-07.jsonl) · [1,968 interface checks](evidence/guardrails-07.json). These tests cannot estimate precision on new films, establish a low real-world false alarm rate or qualify every language. The editor can miss jokes, paraphrases and unfamiliar names.

### Telugu and mixed speech

The 0.7.0 figures below are the comparison baseline. For the 0.8.0 mixed results see [the new measurements](evidence/release-08.json). The optional paired mode retains the start of a TinyASR transcript and uses IndicConformer for compatible Telugu spans. Mixed mode keeps the English pass. A smaller word error rate (WER) means fewer word edits per reference word. A wrong name can spoil a line even when the average WER improves.

| Sample | Clips | Single WER | Paired WER | Exact transcripts |
| --- | ---: | ---: | ---: | ---: |
| First three Telugu development groups | 133 | 29.84% | 22.24% | 50 → 60 |
| Further Telugu development | 107 | 26.48% | 24.26% | 44 → 44 |
| New Telugu clips | 172 | 24.85% | 20.89% | 77 → 79 |
| **All Telugu read speech** | **412** | **26.93%** | **22.21%** | **171 → 183** |
| Mixed synthetic splices | 24 | 13.71% | 12.90% | 7 → 7 |
| Mixed short-gap splices | 24 | 28.85% | 28.85% | 4 → 4 |
| Additional mixed splices | 30 | 30.83% | 30.00% | 6 → 6 |

The Telugu rows compare TinyASR with the optional paired mode on [OpenSLR 66](https://www.openslr.org/66/). Of 2,094 words, edits fell from 564 to 465. Character error fell from 7.94% to 3.62%. The 172 additional clips have 13 speaker IDs, one shared with the earlier groups. One input yielded no draft. On the 107 development clips the previous paired approach reduced exact results from 44 to 39. The new omission check retained 44. Some earlier recordings still performed better with the older decoder.

Both mixed columns include the English pass. The paired column adds Telugu CTC. The [short-gap retry](evidence/indic-mixed-before-07.json) reduced errors from 81 to 75 out of 260 words, with one remaining abstention. On 30 [additional splices](evidence/mixed-validation-first-gap-07.json), regrouping speech reduced errors from 83 to 72 out of 240 and empty drafts from six to four. Two of 30 Telugu-only controls returned mixed scripts, against zero of 30 English controls. These are synthetic splices and read speech. Natural code-switching and word onset accuracy still need independent review.

[Model card](research/model-card.md) · [0.8.0 supplement](research/model-card-08.md) · [Totals](evidence/release-07.json) · [Per-clip Telugu](evidence/indic-validation-07.json) · [48 mixed clips](evidence/indic-mixed-07.json) · [30 more and 60 controls](evidence/mixed-validation-07.json) · [Failures and retries](evidence/incidents-07.md)

## Test evidence

**[0.8.1 application code passed GitHub Actions](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53127670962)** on [Windows](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53127670962/job/164516864025), [Ubuntu](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53127670962/job/164516864221) and [macOS](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53127670962/job/164516864323). The [workflow](.github/workflows/check.yml) lists the checks run for each platform.

The following scenario and performance tables include earlier releases. See the [0.8.2 speech results](#slower-processors) and [0.8.1 editor tests](#what-changed-in-081). All 12 scenarios have a scoped test route. T08 uses a constrained virtual machine for the slow host. T12 covers the tested packages and player versions. The participant studies and production gates remain open.

**[Browse the complete evidence index](docs/EVIDENCE.md)** for individual files, byte counts and SHA-256 digests. The records cover multiple revisions. Logs containing failed trials are retained. Results below describe local tests on the stated hardware and fixtures.

| ID | Result | What ran | Proof |
| --- | --- | --- | --- |
| T01 | Local pass | One split at exactly 15.100 s and byte comparison | [Rust](evidence/rust-06.txt) · [Rebuild](evidence/public-rebuild.txt) |
| T02 | Local pass | Late and missing marks, reading limits and refusal of unsafe export | [Engine cases](evidence/rust-06.txt) |
| T03 | Local pass | Paired context and previously disclosed answers | [Context](evidence/detection-context.json) · [Precision](evidence/precision-revised.json) |
| T04 | Local pass | Overlap, speaker labels and protected captions | [Recovery](evidence/resilience-latest.log) · [Journey](evidence/journey.txt) |
| T05 | Local pass | 16 phrase cases and 12 language examples | [Phrase cases](evidence/phrase-tests.json) · [Language examples](evidence/languages.txt) |
| T06 | Local pass | Frame boundary, three rates, seek, episode change and native captions | [Boundary](evidence/player-boundary.txt) · [Host recovery](evidence/host-recovery-06.jsonl) |
| T07 | Local pass | Remove extension, withdraw access and terminate a worker during playback | [Removal](evidence/chrome-removal.txt) · [Companion](evidence/companion.txt) · [Host recovery](evidence/host-recovery-06.jsonl) |
| T08 | Scoped pass | Two real-time, two-hour runs. No rewrite path and no words on silence or music alone. These 0.7.0 trials do not qualify the new delayed preview. | [Windows](evidence/continuous-07.jsonl) · [Constrained Linux](evidence/slow-07.jsonl) · [Acoustic controls](evidence/acoustic-07.json) |
| T09 | Local pass | Malformed input, edition conflict, storage failure, job cancellation and resume | [CLI](evidence/cli-06.txt) · [Jobs](evidence/jobs-sdk.jsonl) |
| T10 | Local pass | Unapproved service denied, no site injection, manual clock offered | [Signed-out check](evidence/rights-live.txt) · [Blocked origins](evidence/rights-06.txt) |
| T11 | Local pass | Unique canaries in browser, CLI and diagnostics, cancellation and session clearing | [Privacy](evidence/privacy06.txt) · [Recovery](evidence/recovery.txt) |
| T12 | Scoped pass | Clean Windows runner, desktop and native helper upgrade, Chrome extension removal, Debian upgrade, revert and purge. Disposable player trials on Linux. | [Installed journey](evidence/journey-08.txt) · [Debian](evidence/debian-07.txt) · [Chrome](evidence/extension-07.txt) · [Windows CI](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53127670962/job/164516864025) |

### Performance and failures

| Probe | Observation | Raw data |
| --- | --- | --- |
| PF01 · launch | Five Chrome launches with ordinary OS caching took 1.029–1.389 s to an actionable picker. | [Individual launches](evidence/playback-loaded-07.json) |
| PF02 · processing | 43.897 ms p95 on 30 warm Rust runs of 5,000 cues. A separate 5,000-cue browser scan took 443 ms in Chrome and 581 ms in Edge. | [Profile](evidence/profile-07.json) · [Worker](evidence/worker-07.txt) |
| PF03 · playback | 20 ms p95 and p99, all 1,100 transitions observed. Slowest of ten seeks 63.7 ms. Startup included a 2.411 s callback gap. DOM observations only. | [Frame and seek data](evidence/playback-loaded-07.json) |
| PF04 · speech | Paced processing took 0.183 and 0.165 seconds per audio second on average. Worst input lag was 12.63 and 22.91 s. | [Replay results](evidence/endurance-07.json) |
| PF05 · memory | RSS grew 22.82 MB on Windows and 0.12 MB on Linux between minutes 15 and 120. Windows peak 201.21 MB. Linux highest minute sample 220.84 MB. | [Linux limits](evidence/slow-quota-07.txt) · [Hosted run](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53096964383) |
| PF06 · cancellation | Five cancellation points. Maximum acknowledgement 30.11 ms and worker return 43.55 ms. No staging files remained. Retry parsed and 100 files resumed. | [Job events](evidence/cancel-07.jsonl) |

[Measurement methods](docs/testing.md) · [Summary](evidence/SUMMARY.md) · [Incident history](evidence/incidents-07.md) · [Compatibility](docs/compatibility.md) · [Detailed acceptance limits](docs/acceptance.md)

### What remains before production use

| Stage | Available evidence | Still open |
| --- | --- | --- |
| G0 · research | [Decision report](research/G0-2026-12-31.md) and [source register](research/sources.md) | Consented user interviews |
| G1 · engine | [Architecture](docs/architecture.md), [contracts](docs/contracts.md) and golden export tests | More formats and target systems |
| G2 · detection | [Model card](research/model-card.md) · [0.8.0 supplement](research/model-card-08.md), language controls and [review protocol](research/annotation.md) | Independent annotations on rights-cleared material, fluent review and natural prevalence |
| G3 · desktop | [Installed playback](evidence/journey-08.txt), [rebuild](evidence/rebuild-07.txt), [keyboard](evidence/keyboard-07.txt) and [accessibility checks](evidence/axe-07.json) | Independent accessibility study, additional hardware and publisher signing |
| G4 · players | [VLC](evidence/vlc-07.txt), [mpv](evidence/mpv-07.txt), [Kodi](evidence/kodi-07.txt), [Jellyfin](evidence/jellyfin-07.txt), [Plex](evidence/plex-07.txt) and [host recovery](evidence/host-recovery-07.jsonl) | These are isolated tests. No unattended replacement. LibVLC may require a reseek. Plex passed with separate title folders, including a [plain scan](evidence/plex-scan-07.txt). |
| G5 · browser | [Permission trials](evidence/companion-live-07.txt) and [denial tests](evidence/rights_test-07.txt) | Controlled-host grants and keyed provider trials |
| G6 · validation | [Scope by scenario](docs/acceptance.md) and [preserved failures](evidence/incidents-07.md) | Participant studies, sustained device tests and independent sign-off |

### Privacy and recovery

* The desktop and Local extension work offline. Projects, timing copies and exported reports can reveal viewing history. Use a private directory. Session recovery is opt-in. Delete saved copies separately.
* Companion catalog search discloses the title, language and ordinary network metadata to external services. Optional model installation contacts the model host. Use only files and recordings you have permission to process.
* If captions disappear, press **Alt+O**, switch back to the host’s native subtitles and seek to the start of the cue. Preserve the originals before upgrading. To remove a portable edition, close it and remove its folder. Remove unpacked extensions through the browser’s extensions page.
* [Security reporting](SECURITY.md) · [Recovery and rollback](docs/testing.md) · [File and permission guide](docs/streaming-services.md)

## Build

For **0.8.3** put the three verified 0.8.1 Desktop, Local extension and Companion ZIPs and the unchanged Jobs 0.8.2 ZIP in `build/` under their original filenames. Get them from [0.8.2](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.8.2). Run `python tools/release083.py` with Python 3.13. It rebuilds the workspace bundles and checks their pinned hashes before writing the six packages to `build/release-083/`. The instructions below describe the underlying engine build.

The Windows build used Rust 1.101.0 with the GNU toolchain, Python 3.13 and Node 22. Run from the source root with the Windows GNU linker available. The first fetch and target install need a connection. Set the same path mapping for the public build to avoid putting a local Cargo directory into binaries.

```powershell
rustup target add wasm32-unknown-unknown
cargo fetch --locked
if (!$env:CARGO_HOME) { $env:CARGO_HOME = Join-Path $HOME '.cargo' }
$env:CARGO_TARGET_X86_64_PC_WINDOWS_GNU_RUSTFLAGS = "-C link-arg=-Wl,--no-insert-timestamp --remap-path-prefix=$env:CARGO_HOME=/cargo"
$env:CARGO_TARGET_WASM32_UNKNOWN_UNKNOWN_RUSTFLAGS = "--remap-path-prefix=$env:CARGO_HOME=/cargo"
$env:PYTHONUTF8 = '1'
cargo test --locked --offline
cargo build --release --locked --offline
cargo build --release --lib --target wasm32-unknown-unknown --locked --offline
python tools/notices.py
python tools/package.py
python tools/quality_tests.py
node tests/adapter.mjs
node tests/dialogue.mjs
node tests/challenge07.mjs
node tests/context08.mjs
node tests/eval07.mjs
node tests/answer07.mjs
node tests/guardrails07.mjs
python tools/streaming_test.py
python tools/phrase_stream_test.py
python tools/sources_test.py
python tools/kodi_check.py
```

To reproduce the example, choose a new output path. The CLI refuses an existing file.

```powershell
./target/release/nospoil.exe export fixtures/witness.srt fixtures/golden.json build/example.srt
(Get-FileHash build/example.srt).Hash -eq (Get-FileHash fixtures/expected.srt).Hash
```

For the Windows archive check, run `python tools/source_bundle.py`, `python tools/verify_bundle.py` and `python tools/rebuild_test.py` in that order. Exact digests depend on the pinned toolchain and package inputs. The last step uses an empty temporary directory and cached crates. To exercise a relative upgrade path, put both extracted source and built files in the current project and run `./tools/lifecycle.ps1 -PreviousArchive ../NoSpoil-desktop-0.7.0.zip` with the older archive in the parent directory. See [the test guide](docs/testing.md) for browser, playback and speech dependencies.

## All releases

Each tag contains the corresponding source snapshot, public evidence and installation notes. The first three releases are historical prereleases. Use the newest edition for ongoing work.

| Release | What changed | Checksums |
| --- | --- | --- |
| [0.8.3](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.8.3) | Compact captions, audio alignment, owner controls and multilingual review | [SHA-256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.3/SHA256SUMS.txt) |
| [0.8.2](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.8.2) | Single-pass speech drafts in Jobs. Editor and extensions stay at 0.8.1. | [SHA-256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.2/SHA256SUMS.txt) |
| [0.8.1](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.8.1) | Editor lookup, expanded player layouts and mixed numeric speech | [SHA-256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.1/SHA256SUMS.txt) |
| [0.8.0](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.8.0) | Stale frame recovery, mixed speech margins, delayed PCM preview and context checks | [SHA-256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.0/SHA256SUMS.txt) |
| [0.7.0](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.7.0) | Language rules, Telugu and mixed draft recovery, subtitle compatibility, sustained speech and fresh host tests | [SHA-256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.7.0/SHA256SUMS.txt) |
| [0.6.0](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.6.0) | Automatic multilingual flags, paired Telugu recognition, recovery checks and Debian CLI | [SHA-256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.6.0/SHA256SUMS.txt) |
| [0.5.0](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.5.0) | Automatic lookup and selectable speech packs | [SHA-256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.5.0/SHA256SUMS.txt) |
| [0.4.0](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.4.0) | Connected Companion, context filters and long audio drafts | [SHA-256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.4.0/SHA256SUMS.txt) |
| [0.3.0-dev.1](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.3.0-dev.1) | English reveal discovery and review queue | [SHA-256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.3.0-dev.1/SHA256SUMS.txt) |
| [0.2.0-preview.1](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.2.0-preview.1) | Recovery, audit exports and Jobs | [SHA-256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.2.0-preview.1/SHA256SUMS.txt) |
| [0.1.0-alpha.1](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.1.0-alpha.1) | First engine, local editor and extension. Original archive names use `0.1-alpha`. | [SHA-256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.1.0-alpha.1/SHA256SUMS.txt) |

**Archive provenance.** The first six releases were reconstructed from six saved source snapshots. The executable and embedded WebAssembly were rebuilt to remove local build paths. Earlier logs retain the original private-build hashes. Use the release checksum file and [public package comparison](evidence/public-packages.txt) for downloads. Private planning notes, account information, recordings and model weights are excluded.

[Changelog](CHANGELOG.md) · [Package inventory](docs/sbom.json) · [Third-party notices](docs/NOTICE.md)

## Contribute or sponsor

Bring a minimal original SRT or WebVTT example, the expected onset and the version you tested. Examples of missed reveals and ordinary answers in underrepresented languages are especially useful. Please keep commercial captions, video clips, tokens and personal paths out of public issues. See [Contributing](CONTRIBUTING.md).

NoSpoil is available under the [MIT license](LICENSE). Models, datasets and subtitle files retain their own terms.

**[Sponsor @gorantlasadwik on GitHub](https://github.com/sponsors/gorantlasadwik)** to support the project.
