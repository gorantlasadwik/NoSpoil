# NoSpoil

**Read the line when it’s spoken.** NoSpoil helps subtitle editors find answers that appear on screen too early, split the cue at the spoken word and export a separate track. Viewers start with the original captions and can return to them with **Alt+O**.

[![Download 0.6.0](https://img.shields.io/badge/download-0.6.0-28715a)](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.6.0)
[![MIT license](https://img.shields.io/badge/license-MIT-42546e)](LICENSE)
[![Sponsor @gorantlasadwik](https://img.shields.io/badge/Sponsor-%40gorantlasadwik-db61a2?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/gorantlasadwik)
[![Engine checks](https://github.com/gorantlasadwik/NoSpoil/actions/workflows/check.yml/badge.svg)](https://github.com/gorantlasadwik/NoSpoil/actions/workflows/check.yml)

[Install](#install) · [Walkthrough](#walkthrough) · [Automatic lookup](#automatic-lookup) · [Detection results](#detection-results) · [Test evidence](#test-evidence) · [Build](#build) · [All releases](#all-releases)

**0.6.0 is the Windows offline edition.** The manual English timing workflow is usable today. Automatic detection and speech recognition produce review candidates. They can miss a reveal or flag an ordinary answer. The project has passed 10 of 12 scoped local scenarios. Device coverage, independent human review and real-world timing accuracy remain open.

## A three-second spoiler

The [example track](fixtures/witness.srt) displays an entire sentence at 12.000 seconds. In the [reviewed project](fixtures/golden.json), the last two words are spoken at 15.100. One split keeps the first part readable and delays the answer by 3.1 seconds.

| Movie clock | Original | Reviewed |
| --- | --- | --- |
| 12.000 s | Whole sentence | “The only witness was” |
| 15.099 s | Whole sentence | “The only witness was” |
| 15.100 s | Whole sentence | “my sister.” |
| 17.200 s | Cue ends | Cue ends |

[Expected SRT](fixtures/expected.srt) · [Browser boundary log](evidence/player-boundary.txt) · [Windows export comparison](evidence/public-rebuild.txt) · [Linux comparison](evidence/linux.txt)

| Before the answer | At the answer |
| --- | --- |
| ![LibVLC before the split](evidence/vlc-setup.png) | ![LibVLC after the split](evidence/vlc-answer.png) |

These are frames from the synthetic playback check. [LibVLC log](evidence/vlc.txt) · [Restored frame](evidence/vlc-restored.png) · [Public upgrade and rollback](evidence/public-upgrade.txt)

## Install

Download one package for the job you need. Windows archives are portable and unsigned. The offline editor needs a compatible browser and media decoder. No account, model download or local server is needed to edit a track.

| Download | Best for | Start here |
| --- | --- | --- |
| [Windows x64 desktop](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.6.0/NoSpoil-desktop-0.6.0.zip) | Editing local files, playback and CLI export | Extract the folder. Open `index.html` in Chrome or Edge, or run `NoSpoil.cmd`. |
| [Local extension](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.6.0/NoSpoil-extension-0.6.0.zip) | Keeping the editor in Chrome or Edge | Load the extracted folder unpacked. The extension requests no site access. |
| [Companion](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.6.0/NoSpoil-companion-0.6.0.zip) | Permitted video clocks and opt-in subtitle search | Load unpacked, open the toolbar action and follow the [permission guide](docs/companion.md). |
| [Windows Jobs](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.6.0/NoSpoil-jobs-0.6.0.zip) | Batch work and optional local speech drafts | Install Python 3.13 and follow the [Jobs and model instructions](docs/offline/README.md). Weights are separate. |
| [Debian 13 amd64 CLI](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.6.0/nospoil-cli_0.6.0_amd64.deb) | Inspecting and exporting on Linux | Verify first, then run `sudo apt install ./nospoil-cli_0.6.0_amd64.deb`. |
| [Source and test evidence](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.6.0/NoSpoil-source-and-evidence.zip) | Reviewing or rebuilding this version | Extract the archive and follow [Build](#build). |

**[All 34 public downloads matched the staged files byte for byte](docs/DOWNLOADS.md)** across six releases. The verification table includes full SHA-256 values and source commits.

**Verify downloads.** Get [SHA256SUMS.txt](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.6.0/SHA256SUMS.txt) from the same release. Compare the full hash before you open the file. A matching checksum checks integrity. The archives have no publisher signature.

```powershell
Get-FileHash .\NoSpoil-desktop-0.6.0.zip -Algorithm SHA256
Select-String -Path .\SHA256SUMS.txt -Pattern 'NoSpoil-desktop-0.6.0.zip'
```

For a browser extension, visit `chrome://extensions` or `edge://extensions`, enable Developer mode, choose **Load unpacked** and select the directory containing `manifest.json`. The two extensions are separate. Install only the one you need.

## Walkthrough

1. Open a local video and an SRT or WebVTT track. Check that the edition, audio and caption languages match. Keep forced and accessibility tracks protected. ASS and SSA support is limited to inspection.
2. Choose **Editor** when you are ready to see future dialogue. The automatic scan flags possible answers. Use **Next flag** to jump through the results or **Dismiss flag** to skip one.
3. Select a cue and the first word of the second part. Listen for that word and use the playhead or enter its absolute start time in seconds. Text alone cannot tell you the time.
4. **Compare A / B** and check names, speaker labels, punctuation and reading speed. Choose **Approve split** or **Keep source**. Lock reviewed decisions and save the project.
5. Switch to **Viewer** and choose **Conservative** to preview approved changes. **Alt+O** restores Original and clears the offset. Export to a new track. Keep the project and original together for later changes.

![NoSpoil 0.6.0 editor showing a Telugu identity answer, an empty timing field and a disabled approval button](evidence/editor-06.png)

This [browser test](tools/dialogue_ui.py) opens six original test cues in Telugu, Spanish and Japanese. The Telugu cue is flagged for review. The timestamp field stays empty and the protected cue cannot be approved.

## Automatic lookup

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

[Live search and download log](evidence/companion-grant06.txt) · [Source evaluation](research/subtitle-sources.md) · [Companion manual](docs/companion.md)

Coverage depends on the title, release, language, catalog permissions and availability. For restricted streaming hosts, use the independent manual clock. It needs realignment after seeks and ad breaks. NoSpoil cannot access protected tracks or prevent another player’s earlier captions. When no track is available, Jobs can draft one from an authorized local recording. [A sparse 91-minute trial](evidence/film-06.txt) produced 12 cues across 65 regions. The 61 silent or missed regions make manual checking essential.

## Detection results

The automatic scan covers identity answers with **61 language-specific rule sets**. There is also a repeated-phrase check and a first-mention watchlist for up to 32 terms in any script. English has an additional question-and-answer review workflow. Overlaps, earlier disclosures and protected formatting can suppress suggestions. The optional short-clip pause estimate accepts up to 180 seconds and 32 MiB.

| Experiment | Observed result | Evidence |
| --- | --- | --- |
| English false alerts | On 33 development cases, false alerts fell from 19 to 0 and correct word selections rose from 11 to 12. The rules were tuned against these cases. | [Before](evidence/precision-baseline.json) · [After](evidence/precision-revised.json) |
| Browser controls | Chrome and Edge each suppressed 45 English negatives. | [Browser log](evidence/public-checks.txt) · [30-track replay](evidence/public-detection.txt) |
| Language rules | Constructed positive and prior-disclosure checks for every rule set, with six term checks. | [Tests](tests/dialogue.mjs) · [Output](evidence/dialogue06.txt) |
| Scripted English exports | 15 positives, 15 ordinary examples, 15 verified exports and zero independent annotations. | [Scores](evidence/detection-score.json) · [Context](evidence/detection-context.json) |
| Speech routing | 73 configured routes. Model availability and quality vary by language. | [Inventory test](evidence/pack-languages.txt) · [Pack definitions](tools/speech-packs.json) |

### Telugu and mixed speech

The optional paired mode retains the start of a TinyASR transcript and uses IndicConformer for compatible Telugu spans. Mixed mode keeps the English pass. A smaller word error rate (WER) means fewer word edits per reference word. A wrong name can spoil a line even when the average WER improves.

| Sample | Clips | Single WER | Paired WER | Exact transcripts |
| --- | ---: | ---: | ---: | ---: |
| Telugu development | 71 | 32.70% | 21.08% | 29 → 36 |
| Telugu additional development | 31 | 21.97% | 20.81% | 9 → 11 |
| Telugu new speaker group | 31 | 31.82% | 25.97% | 12 → 11 |
| **Telugu total** | **133** | **29.84%** | **22.09%** | **50 → 58** |
| Mixed synthetic splices | 24 | 13.71% | 12.90% | 7 → 8 |
| Mixed transfer splices | 24 | 31.15% | 30.77% | 4 → 4 |

The Telugu sample has 697 words across nine speakers from [OpenSLR 66](https://www.openslr.org/66/). Character error rate fell from 9.96% to 3.25%. The newest group lost one exact transcript and the second mixed set had two empty results. These small read-speech and synthetic tests leave natural bilingual dialogue and precise word onset unqualified.

[Model card and setup](research/model-card.md) · [Comparison totals](evidence/release-06.json) · [Per-item Telugu results](evidence/indic-final.json) · [Mixed trials](evidence/indic-mixed.json) · [Failed trials](evidence/incidents-06.md)

## Test evidence

**[0.6.0 passed GitHub Actions](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53095624607)** on [Windows](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53095624607/job/164416835463), [Ubuntu](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53095624607/job/164416835475) and [macOS](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53095624607/job/164416835349). The [workflow](.github/workflows/check.yml) lists the checks run for each platform.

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
| T08 | **Partial** | Whisper, silence, music, rapid turns and two single-core replays. A separate slow computer and sustained real-time runs remain open. | [Acoustics](evidence/acoustic-06.json) · [Replay](evidence/constrained-06.jsonl) · [Whisper](evidence/whisper-stress-06.jsonl) |
| T09 | Local pass | Malformed input, edition conflict, storage failure, job cancellation and resume | [CLI](evidence/cli-06.txt) · [Jobs](evidence/jobs-sdk.jsonl) |
| T10 | Local pass | Unapproved service denied, no site injection, manual clock offered | [Signed-out check](evidence/rights-live.txt) · [Blocked origins](evidence/rights-06.txt) |
| T11 | Local pass | Unique canaries in browser, CLI and diagnostics, cancellation and session clearing | [Privacy](evidence/privacy06.txt) · [Recovery](evidence/recovery.txt) |
| T12 | **Partial** | Windows folder upgrade and rollback, Debian package in an isolated root, extension removal. Fresh Windows and the full host matrix remain open. | [Public upgrade](evidence/public-upgrade.txt) · [Earlier lifecycle](evidence/journey.txt) · [Debian](evidence/debian-06.txt) · [Firefox](evidence/firefox-final.txt) |

### Performance and failures

| Probe | Observation | Raw data |
| --- | --- | --- |
| PF01 · launch | Five headless launches took 1.024–1.607 s with ordinary OS cache. | [Launches](evidence/playback.json) |
| PF02 · processing | 335.844 ms at the 95th percentile over 30 warm runs of 5,000 cues. | [Profile](evidence/profile.json) |
| PF03 · playback | The baseline measured 20 ms at p95 and p99, with 0 misses in 1,100 observations. Earlier loaded runs missed 9 and 1. A later retry missed 0. The test observed browser callbacks and the DOM. Display scan-out is unmeasured. | [Baseline](evidence/playback.json) · [Nine misses](evidence/playback-concurrent.json) · [One miss](evidence/playback-loaded-04-normal.json) · [Retry](evidence/playback-loaded.json) |
| PF04 · speech | Test inputs vary. Speech over music had one word error. Single-core probes included long stalls. | [Breakdown](evidence/release-06.json) |
| PF05 · memory | Peak 144.62 MB across 120 one-minute sessions sharing a recognizer. | [Samples](evidence/longrun.jsonl) |
| PF06 · cancel | A pre-cancelled batch exited in 25.91 ms. Cancellation during commit can differ. | [Timing](evidence/native.json) · [In-progress trial](evidence/jobs-sdk.jsonl) |

[Measurement methods](docs/testing.md) · [Summary](evidence/SUMMARY.md) · [Incident history](evidence/incidents-06.md) · [Compatibility](docs/compatibility.md) · [Detailed acceptance limits](docs/acceptance.md)

### What remains before production use

| Stage | Available evidence | Still open |
| --- | --- | --- |
| G0 · research | [Decision report](research/G0-2026-12-31.md) and [source register](research/sources.md) | Consented user interviews |
| G1 · engine | [Architecture](docs/architecture.md), [contracts](docs/contracts.md) and golden export tests | More formats and target systems |
| G2 · detection | [Model card](research/model-card.md), language controls and [review protocol](research/annotation.md) | Independent annotations on rights-cleared material, fluent review and natural prevalence |
| G3 · desktop | Offline editor, jobs, restore, [packaging tests](evidence/public-rebuild.txt) | Clean OS and independent accessibility checks |
| G4 · players | [mpv](evidence/mpv.txt), [host recovery](evidence/host-recovery-06.jsonl) and [Kodi resolver](evidence/kodi.txt) | Full installed-host lifecycles. LibVLC may require a reseek. |
| G5 · browser | [Permission trials](evidence/companion-grant06.txt) and [denial tests](evidence/rights-06.txt) | Controlled-host grants and keyed provider trials |
| G6 · validation | [Scope by scenario](docs/acceptance.md) and [preserved failures](evidence/incidents-06.md) | Participant studies, sustained device tests and independent sign-off |

### Privacy and recovery

* The desktop and Local extension work offline. Projects, timing copies and exported reports can reveal viewing history. Use a private directory. Session recovery is opt-in. Delete saved copies separately.
* Companion catalog search discloses the title, language and ordinary network metadata to external services. Optional model installation contacts the model host. Use only files and recordings you have permission to process.
* If captions disappear, press **Alt+O**, switch back to the host’s native subtitles and seek to the start of the cue. Preserve the originals before upgrading. To remove a portable edition, close it and remove its folder. Remove unpacked extensions through the browser’s extensions page.
* [Security reporting](SECURITY.md) · [Recovery and rollback](docs/testing.md) · [File and permission guide](docs/companion.md)

## Build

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
python tools/sources_test.py
python tools/kodi_check.py
```

To reproduce the example, choose a new output path. The CLI refuses an existing file.

```powershell
./target/release/nospoil.exe export fixtures/witness.srt fixtures/golden.json build/example.srt
(Get-FileHash build/example.srt).Hash -eq (Get-FileHash fixtures/expected.srt).Hash
```

For the Windows archive check, run `python tools/source_bundle.py`, `python tools/verify_bundle.py` and `python tools/rebuild_test.py` in that order. Exact digests depend on the pinned toolchain and package inputs. The last step uses an empty temporary directory and cached crates. To exercise a relative upgrade path, put both extracted source and built files in the current project and run `./tools/lifecycle.ps1 -PreviousArchive ../NoSpoil-desktop-0.5.0.zip` with the older archive in the parent directory. See [the test guide](docs/testing.md) for browser, playback and speech dependencies.

## All releases

Each tag contains the corresponding source snapshot, public evidence and installation notes. The first three releases are historical prereleases. Use the newest edition for ongoing work.

| Release | What changed | Checksums |
| --- | --- | --- |
| [0.6.0](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.6.0) | Automatic multilingual flags, paired Telugu recognition, recovery checks and Debian CLI | [SHA-256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.6.0/SHA256SUMS.txt) |
| [0.5.0](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.5.0) | Automatic lookup and selectable speech packs | [SHA-256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.5.0/SHA256SUMS.txt) |
| [0.4.0](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.4.0) | Connected Companion, context filters and long audio drafts | [SHA-256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.4.0/SHA256SUMS.txt) |
| [0.3.0-dev.1](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.3.0-dev.1) | English reveal discovery and review queue | [SHA-256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.3.0-dev.1/SHA256SUMS.txt) |
| [0.2.0-preview.1](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.2.0-preview.1) | Recovery, audit exports and Jobs | [SHA-256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.2.0-preview.1/SHA256SUMS.txt) |
| [0.1.0-alpha.1](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.1.0-alpha.1) | First engine, local editor and extension. Original archive names use `0.1-alpha`. | [SHA-256](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.1.0-alpha.1/SHA256SUMS.txt) |

**Archive provenance.** These releases were reconstructed from six saved source snapshots. The executable and embedded WebAssembly were rebuilt to remove local build paths. Earlier logs retain the original private-build hashes. Use the release checksum file and [public package comparison](evidence/public-packages.txt) for downloads. Private planning notes, account information, recordings and model weights are excluded.

[Changelog](CHANGELOG.md) · [Package inventory](docs/sbom.json) · [Third-party notices](docs/NOTICE.md)

## Contribute or sponsor

Bring a minimal original SRT or WebVTT example, the expected onset and the version you tested. Examples of missed reveals and ordinary answers in underrepresented languages are especially useful. Please keep commercial captions, video clips, tokens and personal paths out of public issues. See [Contributing](CONTRIBUTING.md).

NoSpoil is available under the [MIT license](LICENSE). Models, datasets and subtitle files retain their own terms.

**[Sponsor @gorantlasadwik on GitHub](https://github.com/sponsors/gorantlasadwik)** to support the project.
