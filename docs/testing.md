# Verification and rollback · 2027-01-01 IST

Use PowerShell at the repository root. Run `python tools/evidence_index.py` on a clean checkout before generating new test logs. It compares all evidence filenames, lengths and hashes with the published index. Maintainers can run it with `--write` after reviewing changes. The local development compiler is isolated in temporary storage. On this machine only, use the following before Cargo if it is still present.

```powershell
$env:RUSTUP_HOME="$env:TEMP\nosp-rustup"
$env:CARGO_HOME="$env:TEMP\nosp-cargo"
$env:Path="$env:CARGO_HOME\bin;$env:Path"
```

Follow README.md for offline builds. For local tests use Python 3.13, psutil, numpy, imageio-ffmpeg, Playwright 1.66.1 and installed browsers, Node 22, and the Windows System.Speech desktop voice. Keep lab environments separate. The commands below create synthetic assets under research/lab. No private video is needed.

```powershell
New-Item -ItemType Directory -Force research/lab,build,evidence
./research/voices.ps1
python research/probe.py
cargo fmt --check
cargo test --offline --locked
cargo build --offline --locked --release --example profile
python tools/native_bench.py
python tools/check.py
node tests/adapter.mjs
python tools/quality_tests.py
python tools/browser_test.py
python tools/access.py
python tools/languages.py
python tools/playback.py
python tools/resilience.py
python tools/extension_test.py
python tools/extension_test.py msedge
python tools/chrome_bidi.py
python tools/firefox_test.py
python tools/firefox_addon.py
./tools/vlc.ps1
./tools/mpv.ps1
./tools/lifecycle.ps1 -Playback
```

For this workspace set `$env:PYTHONPATH="$pwd\research\lab\pw"` for Playwright 1.66.1. The system driver 1.48.0 failed on teardown in 159. The headless scripts use temporary profiles. extension_test.py defaults to a locally cached Chromium revision 1248. Firefox uses Selenium and may need geckodriver. No tests use a personal profile. Do not treat a failed extension load as permission to change browser policy.

## Measured Windows baseline

Intel i7-13700H, Windows 11 x64 26300, 16,852,705,280 bytes physical RAM, Acer power plan. No thermal trace or other hardware. Raw samples take precedence over summaries. Local timer data includes other concurrent work. The tests exercise a real decoder in headless browsers. They do not observe display scan-out.

* PF01 five fresh Chrome launches to actionable picker, normal OS cache. See playback.json. Startup of a native installed application on a clean laptop is pending.
* PF02 CLI in native.json includes five process launches and 30 additional warm-cache processes. profile.json isolates the 30 in-process samples after warmup, including a review pass. p95 uses nearest rank. Baseline text only, 5,000 cues. No inference.
* PF03 playback.json records a 25 fps 110-second section, 1,100 distinct cues and 10 seeks. Read mediaTime and visible DOM at frame callbacks. Missed cues count against coverage. Physical display, PiP and sleep recovery are unqualified.
* PF04 compare evidence/tiny.json, cpp.json and faster.json per language. Read research/model-card.md before interpreting costs. PF05 longrun.jsonl samples one-minute chunks across two hours of input, no wall-time or slow-device equivalence. PF06 pre-existing batch cancellation marker, browser batch cancellation, worker loss and simulated full-volume injection. No exhaustive cancellation by phase.
* Automated checks are local. The workflow in .github/workflows has not run on hosted runners. Avoid sharing raw browser driver logs or absolute paths. Selected redacted logs and synthetic measurements are included with the source only.

## Rust and Blood

Run `cargo vendor --locked --offline research/lab/vendor`, then `./tools/linux.ps1` with Docker and the Rust 1.101-slim image. Mounts are read-only. If a fresh runner lacks the image, pull the digest recorded in STATUS.md. For B01–03 fetch the checked 0.0.28 archive with `python research/blood_fetch.py`. Obtain Debian trixie clang and time packages in a disposable Rust image with apt-get --download-only --no-install-recommends install clang time, saving the .deb files to research/lab/debs. Run `./research/blood/reproduce.ps1` after linux.ps1. For isolated samples substitute run.sh for jobs.sh and write blood.csv. Run `python research/blood/summarize.py`.

The common subtask is strict validation and duration summation over 5,000 SRT time rows. Six malformed probes check rejection. Both programs use generic x86-64, optimisation 3 and one thread. The first five executions are new processes, not guaranteed cold filesystem cache. The next 30 use warm cache, alternating isolated binaries or rotating direct and subprocess methods. GNU time measures peak process KiB. Elapsed wall time includes process overhead. The Rust job uses either no external validator or an additional Rust or Blood subprocess, then review, export, verify and file write. It measures the price of this optional check and its boundary. It does not establish performance of replacing all Rust parsing. No adoption. See jobs.json, jobs.csv, blood.json and blood.csv.

## ASR

The speech scripts are private research only. Use the versions and hash records in research/model-card.md. Install the Python binding in a separate environment. For the current computer `$env:PYTHONPATH="$pwd\research\lab\asr"` locates tinyasr 0.3.0. The checked weights and VAD under research/lab are omitted from releases. Run research/packs.py and research/compare_assets.py only for an explicit network acquisition. For synthetic Telugu install espeakng-loader 0.2.4 in research/lab/wheels. Verify platform and licence before reuse. The local scripts assume Windows x64, PyAV, psutil, numpy and imageio-ffmpeg.

```powershell
python research/speech.py synth
python research/speech.py tiny
python research/speech.py cpp
python research/speech.py faster
python research/adverse.py
python research/speech.py tiny --adverse
python research/speech.py cpp --adverse
python research/speech.py faster --adverse
python research/longrun.py
python research/live.py --delay-ms 500 --opt-in
python tools/draft.py research/lab/new.wav build/example.draft.srt --lang en --packs research/lab
```

## Install, revert and remove

A portable directory can run directly. For a versioned Windows install, read the expected hash from a trusted copy of evidence/packages-08.txt. Install only a zip produced by your own verified build. The following commands change the current user's app folder. They are not needed for the portable edition.

```powershell
./tools/install.ps1 install -Archive ./build/NoSpoil-desktop-0.8.0.zip -ExpectedHash 00363a44bfec9f6d1b3995894021cdcccac4d4105cb329ae19864a0739ea4971
./tools/install.ps1 status
./tools/install.ps1 rollback
./tools/install.ps1 remove
```

Run the launcher under LocalAppData/NoSpoil. Keep projects outside version folders. A new archive installs alongside the last one. Rollback requires two versions. Removal checks managed files and refuses modified versions. An earlier trial upgraded 0.3.0-dev.1 to 0.4.0 in a fresh subdirectory, reused the old project and rolled back. For the current clean runner and public upgrades see [the 0.7 checks](../CHECKLIST.md). The releases are unsigned. For a browser extension close all of its local tabs before removal. The extension has no listeners on websites.

## Additional local checks · 1 January 2027

Use an isolated test folder. These are commands for the source bundle. Set the environment variables in the preceding sections for the corresponding Playwright and speech checks. The old archive for the two-build upgrade exists in the original lab only. On a fresh machine retain the first local archive before building the next. With no PreviousArchive the lifecycle test uses a same-code repack.

```powershell
$env:PYTHONUTF8='1'
$env:PYTHONPATH="$pwd\research\lab\pw"
python tools/owned.py
python tools/mobile.py
./tools/lifecycle.ps1 -Playback -PreviousArchive research/lab/pre05/NoSpoil-desktop-0.4.0.zip
python tools/jobs.py target/release/nospoil.exe analyse fixtures/witness.srt
./target/release/nospoil.exe evidence fixtures/witness.srt fixtures/witness.words.json fixture-v1
python research/evaluation.py split research/scenes.jsonl
python research/formats.py
$env:PYTHONPATH="$pwd\research\lab\asr"
python tools/pack_test.py
python tools/job_tests.py
python tools/pack_manager.py install research/lab/managed en --from-folder research/lab
python tools/pack_manager.py status research/lab/managed en
python tools/draft.py research/lab/new.wav build/new.draft.srt --lang en --packs research/lab/managed/en-0b8ad96c026b90e3d47e20fa2b3d7b0c87a68239
python tools/correct.py build/new.draft.srt fixtures/correction.json build/review1.draft.srt
python tools/pack_manager.py remove research/lab/managed en
python research/second_pass.py
python tools/report.py
python tools/matrix.py
python tools/source_bundle.py
```

The correction example requires the precise digest produced by the recorded synthetic English test. Other voices or models need a fresh plan with the current digest and manually reviewed times. The draft and .words.json metadata are private, separate files. They are written sequentially. Check for an orphaned sidecar after interruption. Workers have no implicit download. Keep a trusted copy of each pack outside the managed revision folder. Delete only when jobs have ended. The manager supports one pinned revision. Damaged revisions require a manual inspection before replacement.

The format probe additionally needs defusedxml and PyAV 19.0.2. The second pass needs the matching local faster-whisper model and wheels and an isolated dependency set. On this Windows machine the explicit lab setup command was `python -m pip install --no-cache-dir --no-build-isolation --disable-pip-version-check --no-deps --target research/lab/align3 stable-ts==2.19.1 torchaudio==2.11.0 torch==2.11.0`. It relies on existing supporting Python packages. The older compare_assets.log records an unused cp313t PyAV download. The current acquisition script omits that wheel and includes espeakng-loader. No bindings, weights or audio ship in a build.

## Additional verification

The packaged Tk test uses a withdrawn window in the same environment as the installed research binding. Use the source folder as current directory. The private lab contains the prior build, downloaded runtime, test models, media and player binaries. These local paths are conveniences on the measured computer. A fresh checkout must provision them first. The previous archive digest starts with c49913f7. Without it the ordinary lifecycle command tests repackaging only.

```powershell
$env:PYTHONUTF8='1'
$env:PYTHONPATH="$pwd\research\lab\asr"
python tools/workbench_test.py
python tools/library_test.py
python research/onsets.py
python research/recheck.py
./research/transfer.ps1
python research/transfer.py
./research/review30.ps1
python research/run30.py
$env:PYTHONPATH="$pwd\research\lab\pw;$pwd\research\lab\asr"
python tools/revision_test.py
python tools/recovery_test.py
python tools/owned.py
python tools/mobile.py
python tools/axe_test.py
python tools/contrast.py
python tools/load_trial.py
./tools/lifecycle.ps1 -Playback -PreviousArchive research/lab/pre05/NoSpoil-desktop-0.4.0.zip
python tools/host_recovery.py
python tools/matrix.py
python tools/report.py
python tools/source_bundle.py
python tools/verify_bundle.py
```

Axe-core 4.10.3 is expected under research/lab/a11y/node_modules. The contrast test uses Pillow 12.2.0. It hides only the text at the flagged selector and samples the underlying screenshot across the full text rectangle. Lowest measured contrast was 10.51 to 1. It does not test visual comfort or screen reader behaviour. The host restart test kills only its own disposable player processes. Selenium 4.51.0 uses temporary Chrome and Firefox test profiles. Keep the older restricted startup failures for comparison. The software and speech tests are engineering checks. Acceptance scope is in [the scenario ledger](acceptance.md).

## Isolated rebuild

After creating the source ZIP on Windows, run `python tools/rebuild_test.py` from the original workspace. It compares the archived source to disk first. It then builds in an empty temporary directory with a new Cargo target folder and the pre-existing offline crate cache, exercises both test suites, regenerates notices and compares the resulting app files. A deliberately unrelated file in each build folder must stay out of the ZIP. The 0.3 test also rejects differences in any archive entry and compares every byte of the three Windows packages. Keep the included .cargo/config.toml when extracting the source.

## 0.3 automatic detection and incident tests

Build from the root using README.md first. The UI, automatic speech controls and eight-cue comparisons below use the local lab environments described above. The generated WAV files are excluded from all archives. Generate the 30 script controls using the Windows voices before scoring. No human records are used. The earlier comparison script uses the checked-out detector. To reproduce the historical v1 results exactly use the previous source and binary together. The old 12/15 result in script-comparison.json belongs to v1.

```powershell
$env:PYTHONUTF8='1'
./research/review30.ps1
python research/run30.py
python research/blind.py
python research/score_scan.py
python research/pair_encoder.py
python research/challenge.py
$env:PYTHONPATH="$pwd\research\lab\asr"
python research/corroborate.py
python research/corroborate.py --retry
python research/te_retest.py
foreach($case in 'new','quiet','noise','silence') {
  python research/live_endpoint.py --opt-in --delay-ms 500 --case $case
  python research/live_endpoint.py --adaptive --opt-in --delay-ms 500 --case $case
}
$env:PYTHONPATH="$pwd\research\lab\pw"
python tools/player_boundary.py
python tools/detection_ui_test.py
python tools/annotation_test.py
node tests/adapter.mjs
```

Run source_bundle.py and verify_bundle.py after evidence writers finish. The source archive is a snapshot. A changing file will fail the comparison. To verify reproduction run `python tools/rebuild_test.py` in a trusted workspace. Its input must match the current files.

**Interpreting the results**
The first context challenge is archived as detection-context-first.json. The shorter context intentionally lacks a disclosure four lines back. The revised rules were tuned with these examples. The separate speech check initially offered eight matches. Adding the gap rule raised this to nine. Re-decoding count mismatches offered eleven. All runs preserved the 150 ms onset tolerance. The UI uses decoded audio levels alone. The optional jobs tool can require speech confirmation. Neither route auto-approves a proposal.

## 0.4.0 recognition and false-positive checks

Use the prepared Windows environment above. The local jobs helper can also run from source with `python tools/workbench.py` after setting the speech PYTHONPATH. The folder containing the verified .gz weights in this workspace is research/lab. Select that folder in Install local pack. The Telugu and mixed controls share the same installed copy. See [model card and phrase review example](../research/model-card.md) for the pinned revisions and review commands.

For private reproduction, use [OpenSLR 66](https://www.openslr.org/66/), Google 2018 and 2019, CC BY-SA 4.0. The native trial uses only complete entries verified against the supplied indexes. These commands fetch the source indexes and two bounded prefixes when absent. Keep the files in the excluded lab.

```powershell
New-Item -ItemType Directory -Force research/lab/slr66 | Out-Null
foreach ($group in 'female','male') {
  if (!(Test-Path "research/lab/slr66/$group.tsv")) {
    curl.exe --fail --location "https://www.openslr.org/resources/66/line_index_$group.tsv" -o "research/lab/slr66/$group.tsv"
  }
  if (!(Test-Path "research/lab/slr66/$group.prefix")) {
    curl.exe --fail --location --range 0-8388607 --max-filesize 8500000 "https://www.openslr.org/resources/66/te_in_$group.zip" -o "research/lab/slr66/$group.prefix"
  }
}
$env:PYTHONUTF8='1'
$env:PYTHONPATH="$pwd\research\lab\asr"
python research/slr66.py
python research/switch_eval.py
python research/route_eval.py
python research/draft_check.py
python research/switch_transfer.py
python research/voice_transfer.py
python research/precision.py
python research/challenge.py
python research/selective.py
python research/corroborate.py --retry
python tools/phrase_tests.py
python tools/workbench_test.py
python tools/kodi_check.py
python tools/quality_tests.py
```

Run the earlier review30 synthesis step first on a fresh machine. For the 0.3 baseline, run `python research/precision.py --baseline` with the archived 0.3 engine in an isolated checkout. Do not replace the baseline in this tree. The 16 phrase controls use constructed token timings. A matched phrase supplies a listening range only. Both Telugu and mixed corrections invalidate word times.

The optional Kodi experiment is at `build/adapters/service.subtitles.nospoil-0.1.0.zip`. The check extracts its real Python resolver, verifies the manifest and exercises local files without pretending to run Kodi. Keep the service disabled in production. The archive digest is in evidence/kodi.txt. The unsigned package can be rebuilt from source using the command above.

Load testing uses one background speech process. The Windows jobs SDK requests below-normal priority on transcription and batch processing so interactive playback can run first. The test uses the same process flags. The DOM mutation observer records secondary observations. The pass criteria still require 1,100 sampled cues, p95 at most 80 ms, p99 at most 150 ms and each seek at most 250 ms. Neither a DOM change nor a video callback proves physical display time.

## Optional subtitle companion checks

See [setup, run commands and removal](companion.md) and [catalog evidence](../research/subtitle-sources.md). The tests below use generated or open-project fixtures. Public queries are confined to the commands with --live. The final command uses a pre-granted Archive origin in a disposable unpacked copy to test the download. It does not change the release manifest. No user profile, paid plan, login or private title is needed. The owned test video uses an intercepted reserved test origin and actual HTML media and captions.

```powershell
$env:PYTHONUTF8='1'
python tools/sources_test.py
python tools/sources_test.py --live
$env:PYTHONPATH="$pwd\research\lab\asr"
python tools/film_test.py
$env:PYTHONPATH="$pwd\research\lab\pw"
python tools/companion_test.py
python tools/companion_test.py msedge
python tools/companion_test.py --live
python tools/companion_test.py --live --archive-grant
```

For release integrity run the following after the build commands and once evidence writers finish. The previous archive must be present to reproduce the real upgrade test. Do not use the source builder to replace a trusted checksum before validating an existing handoff.

```powershell
python tools/verify_bundle.py
python tools/rebuild_test.py
```

The private 91-minute generated file contains four occurrences of a short synthetic recording separated by digital silence. This checks the clock, region boundaries, output collision and parsing. It does not represent a commercial movie or a 91-minute continuous dialogue evaluation. See evidence/film.txt. A pre-existing test snapshot may have fewer evidence entries than a later snapshot containing its build log.

## 0.5.0 · repeatable checks

Run at the repository root after preparing the earlier media fixtures and pinned dependency environments. For this run the speech runtime was also installed into research/lab/isolated05 after a Windows login failure. The model fetch and --live tests use network access. The archived sample audio and weights are excluded from the source bundle.

```powershell
cargo test --locked --offline
cargo build --locked --offline --release
cargo build --locked --offline --release --lib --target wasm32-unknown-unknown
python tools/notices.py
python tools/package.py
./build/desktop/NoSpoil.cmd
./tools/lifecycle.ps1 -Playback -PreviousArchive research/lab/pre05/NoSpoil-desktop-0.4.0.zip
python tools/script_ui_test.py
python tools/rights_test.py
python tools/companion_test.py
python tools/companion_test.py msedge
python tools/companion_test.py --live
python tools/companion_test.py --live --archive-grant
python tools/sources_test.py --live
python tools/pack_manager.py fetch research/lab/pack05 hi
python tools/language_test.py
python tools/quality_tests.py
python tools/workbench_test.py
python tools/film_test.py
python research/te_consensus.py
python research/dual_eval.py
python research/draft_check.py
python tools/load_trial.py
python tools/matrix.py
python tools/report.py
python tools/source_bundle.py
python tools/rebuild_test.py
python tools/verify_bundle.py
```

The companion outage test intercepts requests on the fictional owned player. Live catalogue calls use only public titles. Grant mode moves optional origins into a temporary test manifest. The second profile substitutes the owned test origin. Upgrade testing requires the archived 0.4.0 desktop ZIP. For mixed research use the previously described Telugu and synthetic speech fixtures with both pinned packs.

## 0.6.0 · local qualification checks

Use the Windows commands in README.md first, then the following at the repository root. Keep the earlier fixtures and isolated environments described above. The CLI package needs the offline Rust image and vendored dependencies from the Linux instructions. Place the previous Windows ZIP and its verified source-and-evidence ZIP under research/lab/pre06. Use Python 3.13 and local test-only environments for TinyASR 0.3.0, PyAV, NumPy, psutil, imageio-ffmpeg, Playwright and sherpa-onnx plus sherpa-onnx-core 2.0.4. Native Telugu evaluation requires the two archives and line indexes recorded by research/slr66.py. See research/indic_release.py for additional byte ranges and integrity checks. Only --live, rights_live.py, the optional weight fetch and missing research corpora use the internet.

```powershell
cargo test --offline --locked
cargo build --offline --locked --release
cargo build --offline --locked --release --lib --target wasm32-unknown-unknown
python tools/notices.py
python tools/package.py
./build/desktop/NoSpoil.cmd
./tools/lifecycle.ps1 -Playback -PreviousArchive research/lab/pre06/NoSpoil-desktop-0.5.0.zip
./tools/linux.ps1
python tools/debian_test.py
node tests/dialogue.mjs
node tests/adapter.mjs
python tools/script_ui_test.py
python tools/dialogue_ui.py
python tools/detection_ui_test.py
python tools/privacy06.py
python tools/rights_test.py
python tools/rights_live.py
python tools/companion_test.py
python tools/companion_test.py msedge
python tools/player_boundary.py
python tools/host_recovery.py
python tools/resilience.py
python tools/quality_tests.py
python tools/job_tests.py
python tools/workbench_test.py
python tools/pack_manager.py fetch research/lab/managed te-ctc
python tools/indic_test.py
python research/indic_eval.py
python research/indic_eval.py 16000
python research/indic_prefix.py
python research/hybrid06.py
python research/indic_spacing.py
python research/boundaries06.py
python research/indic_release.py
python research/indic_mixed06.py
python research/acoustic06.py
python research/constrained.py
python research/stress06.py
python tools/load_trial.py
python tools/release_checks.py
python tools/matrix.py
python tools/report.py
python tools/source_bundle.py
python tools/rebuild_test.py
python tools/verify_bundle.py
```

Use the verified model.int8.onnx and tokens.txt under research/lab/indic06 for the research scripts. For a new setup copy both from the revision-specific directory created by fetch. The private comparison cache produced by indic_spacing.py contains recognized speech. Keep it in research/lab, excluded from distribution. The first and second groups contributed to rule development. The third group was evaluated after the boundary rules were fixed. No participant evidence is inferred. The measured real-time factors include both decoding paths, data loading and comparison in the same process. The first constrained run changed the test process priority back to normal after eight minutes of audio due to starvation. Replay applies that change at the next session boundary. Deployment worker priority stays unchanged.

The two 120-minute speech probes replay at CPU speed on separate logical processors. Inputs in constrained.py include 20 seconds of test signal per minute. The sparse stress06.py probe alternates short tests of whispers, music, silence and rapid speech with silence-only minutes. Their low average processing times include silence. Report worst push time independently. Do not extrapolate to uninterrupted film dialogue, physical presentation or another device. Use the observed traces in evidence, including earlier failed trials. The commands that write standard output can be captured with Tee-Object under the filenames listed in docs/acceptance.md. release_checks.py reads those recorded files.

The signed-out rights check loads only a public service information page. It observes extension attempts and denies any injection or helper attempt, with no login. The offline origin checks give a temporary test extension host grants so that a lack of access cannot mask a missing site refusal. These do not establish creator permissions.

## Reproduce 0.7.0

Run the build commands in the top-level README first. In a separate working copy install the test dependencies and prepare the generated clips as described above. The integration commands may overwrite their own evidence filenames. Archive your first measurements before repeating them. No network is required for playback, the speech tests with cached inputs, or analysis of existing logs.

```powershell
cargo build --offline --locked --release --example profile
python tools/native_bench.py
python tools/previous_release.py desktop jobs extension companion
./tools/lifecycle.ps1 -PreviousArchive build/previous/NoSpoil-desktop-0.6.0.zip -Playback
python tools/host_recovery.py
python tools/host_lifecycle.py build/previous
python tools/indic_test.py
python tools/film_test.py
python tools/cancel07.py
python tools/dialogue_ui.py
python tools/review07_ui.py
python tools/axe_test.py
python tools/access.py
python tools/mobile.py
python tools/extension_test.py
python tools/firefox_test.py
python tools/companion_test.py
python tools/companion_test.py msedge
python tools/rights_test.py
$env:NOSPOIL_TIMING_RUN='loaded'
python tools/playback.py
Remove-Item Env:NOSPOIL_TIMING_RUN
```

For the hosted Windows registry test use the [CI job](../.github/workflows/check.yml). The workflow provisions Selenium 4.51.0 and imageio-ffmpeg 0.6.0. It installs the real previous native helper on an ephemeral runner. A user machine should use the packaged registration command only if the user wants the optional keyed providers.

The following tests request public demonstration titles, pregrant file access in a throwaway Chromium profile and count returned cues. Provider outages and updated captions can change the results. They require Playwright Chromium build 1248. The first matrix digest covers decoded text. The subsequent matrices hash the input bytes. The final matrix checks distinct URLs once even when tags are aliases.

```powershell
python tools/companion_test.py --live --archive-grant
python tools/caption_matrix07.py --live-blender
```

### Local speech and data

Use Python 3.13, TinyASR 0.3.0, PyAV 19.0.2, NumPy 2.4.4, psutil 7.2.2 and the two 2.0.4 Sherpa packages in the [model card](../research/model-card.md). Use only permitted local speech and verify pack digests. The Telugu experiment expects OpenSLR 66 metadata, prefixes and offsets as described in research/slr66.py, research/indic_release.py and research/indic07.py. Keep all recordings, voice outputs and runtime files under the ignored research/lab directory. The tests store metrics and clip IDs separately. Mixed fixtures use local English speech synthesis and Telugu recordings. This does not simulate the full range of natural speech.

```powershell
python research/indic_validation07.py
python research/indic_mixed07.py
python research/mixed_validation07.py
python research/acoustic06.py
python research/paced07.py build/continuous-repeat.jsonl
python tools/endurance_summary.py
python tools/release07.py
python tools/source_bundle.py
python tools/verify_bundle.py
python tools/rebuild_test.py
```

The paced trial opens a new log exclusively and runs for two hours. The Windows fixture uses the existing Microsoft voice tracks. The [Linux job](../.github/workflows/endurance.yml) generates different speech with eSpeak NG and runs without network access on a disposable host. The validator checks the saved logs in evidence, where each minute represents 600 sequential 100 ms blocks. It requires 120 completed minutes, increasing sample origins, the recorded Linux limits and successful draft-only file controls. The opening measure counts the known target word in each probe. It cannot detect a different missing word. Peak delay is input scheduling lag, not an utterance endpoint statistic. The mean RTF excludes deliberate pacing sleeps.

### Disposable players and library servers

Build the image once and use local disposable profiles. The VLC Qt automation assumes the specified virtual screen size and an English menu. No private media directory is mounted. The Jellyfin image is pinned by digest. The server has no external network, the client shares its loopback interface and the media mount is read-only for the server.

```powershell
docker build -t nospoil-test-players:0.7 -f tools/Player.Dockerfile tools
New-Item -ItemType Directory -Force build/player-results | Out-Null
foreach ($hostName in 'mpv','vlc','kodi') {
  docker run --rm --network=none --cap-drop=ALL --security-opt=no-new-privileges --memory=2500m --cpus=3 --mount "type=bind,src=$pwd/adapters,dst=/test/adapters,readonly" --mount "type=bind,src=$pwd/tools,dst=/test/tools,readonly" --mount "type=bind,src=$pwd/fixtures,dst=/test/fixtures,readonly" --mount "type=bind,src=$pwd/build/player-results,dst=/out" nospoil-test-players:0.7 timeout 130 xvfb-run -a -s '-screen 0 1100x760x24' dbus-run-session -- sh "/test/tools/$($hostName)_lifecycle.sh"
  if ($LASTEXITCODE) { throw $hostName }
}
docker pull jellyfin/jellyfin@sha256:fea863d0cd9ec445985d9c75fc6ed64e38a1d2766cf0c250a33d553f4fc1b771
python tools/jellyfin_test.py
docker pull plexinc/pms-docker@sha256:78be67b5a53da4ca21c9c78614486b9e54a39715f2c4eb558b451c7ff49e02ff
python tools/plex_test.py
```

For Plex, allow several minutes for the refresh queue to finish. The default test requests both a library scan and title metadata refresh. Use `--scan-only` to omit metadata refresh, or `--identical` to keep the second Telugu track byte-identical to the first. The same four-track expectation applies to all variants.

The Windows-targeted library checks call the native NoSpoil CLI to create a distinct project and output for each edition and language. Only the disposable test directory is modified. A rejected server request or a failed track count fails the relevant integration test.

## Post-release playback check

During a separate check of the extracted 0.7.0 ZIP, Chrome passed and Edge 159.0.4402.78 showed the complete original subtitle after starting from 14.6 seconds. The [first failure and repeat](edge-observation.txt) are both retained. The first run did not capture the player status, frame timestamps or the exact transition time. The cause is unresolved. If playback reverts to Original, pause, verify the edition and offset, seek back and reselect approved edits only when the clock is stable.

The unchanged test passed on both browsers on repeat. In six additional runs with a frame observer, four in Edge and two in Chrome, the largest sampled absolute gap between playback time and frame time while playing was 29.02 ms. [The replay data](clock-replays.json) records events in order with event name, monotonic time in milliseconds, media clock seconds, frame time in seconds when available, paused state, seeking state and readyState. There is no camera or display latency measurement.

A separate [controlled test](../tools/clock_recovery.py) ran five ordinary split checks per browser, shifted reported frame times back 500 ms during playback, then checked for pause, Original, explicit reactivation and a correct split. Both browsers paused after two altered frames. This demonstrates one route back to Original. It cannot establish the cause of the observed failure. During test development, the app's content security policy blocked an evaluated wait predicate. The test now waits on the video element's seeking property.

Run in a disposable checkout with the generated demo and Playwright versions above. Set the page path to the extracted desktop ZIP or use the built desktop shown here. The full browser suite writes screenshots, so keep it separate from the archived evidence.

```powershell
$env:NOSPOIL_TEST_PAGE = (Resolve-Path ./build/desktop/index.html).Path
python tools/browser_test.py chrome msedge
python tools/clock_recovery.py
Remove-Item Env:NOSPOIL_TEST_PAGE
```

## Reproduce 0.8.0

Run the README build first. Use the same test dependencies, generated WAVs, browser profiles, model files, VAD, OpenSLR 66 ranges and 0.7.0 fixture instructions above. Preserve a clean copy for checking evidence. Test commands regenerate observations. The workbench test needs a reference draft at research/lab/new.draft.srt from the earlier fixture run with the same input bytes. The hosted Windows checks install the two native registrations in a disposable VM only. Avoid using production browser profiles.

```powershell
python tools/evidence_index.py
python tools/previous_release.py desktop extension companion jobs debian
./tools/lifecycle.ps1 -PreviousArchive build/previous/NoSpoil-desktop-0.7.0.zip -Playback
python tools/host_lifecycle.py build/previous
python tools/debian_test.py build/previous/nospoil-cli_0.7.0_amd64.deb
python tools/clock_recovery.py
python tools/playback.py
$env:NOSPOIL_TEST_BROWSER = 'msedge'
python tools/playback.py
Remove-Item Env:NOSPOIL_TEST_BROWSER
node tests/context08.mjs --baseline
node tests/context08.mjs
python tools/indic_test.py
python tools/workbench_test.py
python tools/film_test.py
python tools/streaming_test.py
python tools/pipe_test.py
python research/paced08.py build/new-paced.jsonl 5
python research/mixed08.py > build/new-mixed.jsonl
python tools/cancel07.py
python tools/companion_test.py
python tools/rights_test.py
python tools/axe_test.py
python tools/mobile.py
```

The reference availability check uses the network. Run `python research/link_check08.py --public-references` for status and content-type checks. Use `python tools/companion_test.py --live` for public catalog probes. The pinned Jobs test reads actual model weights from research/lab and exercises a 1× PCM pipe. It checks explicit opt-in, malformed final samples, provisional updates before commits, target word counts, and the absence of output files. The 300-second paced trial uses time since the scheduled end of each packet for intake lag. It measures the age of the newest block in a batch when decoding finishes and time since the estimated end of the last word when commits arrive. These are different clocks. Earlier 120-minute trials cover the previous synchronous decoder only.

A clean, identical build can compare current packages with the published records using `python tools/release08.py`. This command intentionally fails for different package hashes and expects the Debian CLI. Its data reconciliation does not establish language accuracy. The source-bundle test requires the same Windows GNU toolchain as the release.

## Dense speech on Windows

These [post-release measurements](dense-08.json) use the 0.8.0 decoder and the same SHA-256 for all eight inputs. Each 110-second input has eight repetitions of a four-question synthetic English clip and ends with silence. The tests count occurrences of the target word “who” in committed text. The delay column measures the worst time since the recognizer's estimated end of the last word of a commit. It does not measure the first word, correctness of the full transcript or time to display.

Use the Windows speech environment described above, including the local English and VAD packs. From the repository root, generate the fixture and then run the [probe](../research/dense08.py). For each variant append the options in the table to the last command. Logical CPU numbers are machine-specific.

```powershell
./research/voices.ps1
python research/probe.py
python research/adverse.py
python research/dense08.py
```

| Run | Options | Outcome | Processed / accepted packets | Targets | Max commit delay |
| --- | --- | --- | ---: | ---: | ---: |
| desktop | Default | complete | 1100 / 1100 | 32 | 5.002 s |
| desktop-repeat | Default | complete | 1100 / 1100 | 32 | 3.446 s |
| cpu4-one | `--cpu 4 --threads 1` | complete | 1100 / 1100 | 32 | 3.563 s |
| cpu19-two | `--cpu 19` | capture_overrun | 134 / 154 | 2 | Incomplete |
| cpu19-one | `--cpu 19 --threads 1` | capture_overrun | 224 / 244 | 4 | Incomplete |
| cpu19-early | `--cpu 19 --threads 1 --experiment earlier` | capture_overrun | 127 / 147 | 1 | Incomplete |
| cpu19-batch | `--cpu 19 --threads 1 --experiment batch` | capture_overrun | 110 / 130 | 0 | Incomplete |
| cpu0-batch | `--cpu 0 --threads 1 --experiment batch` | complete | 1100 / 1100 | 32 | 4.333 s |

The initial runs used an inline version of this probe. The desktop repeat used the published script. Input arrives at ten packets per second. On a full queue the decoder cancels the preview and the test returns a failure code. A partial count is not a successful transcript. The earlier and batch variants change only the benchmark process, trying a quiet rollover after nine seconds or deferring input to one-second groups. The batch variant can hold additional unreported audio, so use it only to assess completion.

Different runs could overlap other work. CPU affinity and thread changes do not isolate a single cause or simulate a specific low-end device. Keep live timing disabled. For unreliable playback, use the original track or prepare an offline draft for review.

## Reproduce 0.8.1

Run the build commands in the [README](../README.md#build) from a clean checkout on Windows. The Rust CLI and Wasm retain version 0.8.0. This patch updates the editor, Companion, Local and Jobs. To recreate the desktop tests on this Windows lab use the prior voice fixtures and speech environment described above. Use Python 3.13 with NumPy, Playwright, Selenium, imageio-ffmpeg and the pinned model bindings. The old Windows ZIPs are downloaded only for explicit upgrade trials. Retain a clean copy of the published evidence before rerunning the scripts.

```powershell
python tools/evidence_index.py
python tools/previous_release.py desktop extension jobs companion
Copy-Item build/previous/NoSpoil-jobs-0.8.0.zip build/
python tools/opening_test.py
python tools/catalog_test.py
python tools/finder_test.py
python tools/companion_test.py
python tools/companion_test.py msedge
python tools/rights_test.py
python tools/lookup_access.py
python tools/axe_test.py
python tools/mobile.py
python tools/clock_recovery.py
$env:NOSPOIL_TIMING_RUN = "loaded"
python tools/playback.py
$env:NOSPOIL_TEST_BROWSER = "msedge"
python tools/playback.py
Remove-Item Env:NOSPOIL_TEST_BROWSER,Env:NOSPOIL_TIMING_RUN
./tools/lifecycle.ps1 -PreviousArchive build/previous/NoSpoil-desktop-0.8.0.zip -Playback
python tools/host_lifecycle.py build/previous
python tools/pipe_test.py
python tools/indic_test.py
python tools/workbench_test.py
python tools/film_test.py
python tools/cancel07.py
python research/number081.py
python research/mixed08.py > build/repeat-mixed.jsonl
python research/controls081.py > build/repeat-controls.jsonl
python research/paced08.py build/repeat-120.jsonl 120
python tools/endurance081.py build/repeat-120.jsonl
```

The numeric comparison reopens the same fixture under the old package, the update and the old package again. Each step gets a fresh directory. The two updated workers verify parsed SRT, speech activity in both English intervals, identical digits and refusal to overwrite earlier outputs. The supplemental Telugu controls use the other 142 recordings from the same OpenSLR validation pool. Script changes can be legitimate borrowings. A written reference is insufficient to establish a genuine language switch.

For the following live checks, the catalog tests send public test titles and languages. The grant variant runs in a disposable profile with explicit file-host grants. The real YouTube test uses a signed-out terms page. None of these commands needs a streaming account or a keyed provider. Use the [service matrix](compatibility.md) when interpreting results.

```powershell
python research/link_check08.py --public-references
python tools/catalog_test.py --live
python tools/finder_test.py --live
python tools/companion_test.py --live --archive-grant
python tools/caption_matrix07.py --live-blender
python tools/rights_live.py
```

The [packaging comparison](../evidence/documentation-081.json) maps the browser network trials to the final archives. Only README.md and companion.md changed between these runs and the shipping packages. The offline browser, installer, extension upgrade, collision, dual-worker and PCM tests were repeated on the final ZIPs. Reconcile published observations on a matching release build with `python tools/release081.py`. The five-source test downloads two Blender tracks, a NASA WebVTT track, an Internet Archive file, a Commons track and a Subtitle DB result. The separate direct-access run checks a search with no helper in desktop, Local and Companion. Its browser-only proof covers Commons and The Subtitle DB.

```powershell
python tools/source_bundle.py
python tools/verify_bundle.py
python tools/rebuild_test.py
```

The source archive check needs the same Windows release toolchain and flags. Rebuilding from the tag is required to compare the original source ZIP, since the download audit is necessarily committed after publication.

### Reading the 120-minute result

The [raw Windows run](../evidence/paced-120-081.jsonl) used the same streaming code as the 0.8.0 decoder. Compare the five input hashes with the opening record of continuous-07.jsonl. Each 60-second slot is padded with silence. Two decoder threads used normal Windows scheduling while other work could run. RAM is process RSS sampled once per minute. The negative growth is an endpoint difference. It does not imply that peak memory fell. Processing time divided by audio duration includes silent intervals. Each preview may be wrong or replaced. The last word of each nonempty update supplies the delay estimate. No word onset was independently verified.

Run `python tools/endurance081.py evidence/paced-120-081.jsonl` for the [published summary](../evidence/endurance-081.json) and `python research/dense08.py --experiment quiet` for the [short-pause experiment](../evidence/quiet-081.json). The latter remains a benchmark-only variation.

## Reproduce 0.8.2

Start with the [Windows build](../README.md#build), Python 3.13 and the private test setup for [0.8.1](#reproduce-081). Generate the same rapid and adverse inputs with the [dense test instructions](#dense-speech-on-windows). Verify the audio hash against [the original](dense-08.json). Use the known TinyASR 0.3.0, PyAV, NumPy, psutil, English, Telugu, VAD and optional Sherpa packs. Keep the private recordings, OpenSLR 66 prefixes, model files and synthetic voices outside the release. The commands below use local test directories on the development machine. Use a fresh disposable checkout to avoid overwriting evidence. Copy the verified 0.8.0 Jobs ZIP into build for the numeric rollback trial.

```powershell
$env:PYTHONPATH="$pwd\research\lab\runtime07;$pwd\research\lab\sherpa07"
$env:PYTHONUTF8="1"
python tools/streaming_test.py
python tools/phrase_stream_test.py
python tools/pipe_test.py
python tools/pipe_test.py --phrases
python tools/workbench_test.py
python tools/indic_test.py
python tools/film_test.py
python tools/cancel07.py
python research/number081.py --jobs-082
python research/phrase_adverse.py
python research/phrase_telugu.py
python research/phrase_windows.py --all
python research/phrase_windows.py --extended
python research/dense08.py --cpu 19 --threads 1 --experiment phrases
python research/dense08.py --cpu 19 --threads 1
python research/dense08.py --cpu 19 --threads 1 --experiment phrases
python research/phrase_endurance.py 19
python tools/release082.py
```

CPU numbers depend on the host. The middle run uses the incremental decoder and failed with decoder_overrun on this computer. A failed run prints partial metrics then exits nonzero. Retain failures. Both modes use the same 20-packet queue and two-second decoder limit. A phrase can wait up to three seconds (Telugu 5.6 seconds) for a boundary before processing. Dense measurements use word end from the recognizer and the scheduled packet clock, including processing and phrase buffering. Any word errors or clock errors can affect those measurements. Standard input has no source timestamps, so the pipe can measure only after intake. The rapid fixture repeats the same eight words. Scoring ignores case and punctuation.

The endurance command feeds the fixed sparse program without sleeping and measures decoder throughput. It has no live intake queue. The earlier [paced trial](../evidence/endurance-081.json) used the incremental decoder. The Telugu comparison also runs without pacing, uses the 71 earlier OpenSLR 66 development clips and saves aggregate scores and per-clip errors without audio or transcripts. No human labels or automatic approval are inferred from either test. The final release script checks saved records against the packaged binaries.

The Telugu control in phrase_telugu.py always uses the initial three-second window. The [window experiment](../research/phrase_windows.py) can replay three alternative policies with --all. The original diagnostic compared 5.6 s with a 160 ms pause, 3 s with a 320 ms pause, and 5.6 s with a 320 ms pause. The release uses 5.6 seconds with 160 ms of quiet for Telugu, retaining 3 seconds with a 160 ms pause on other packs. The extended run compares the two budgets on 172 different clips from the earlier validation pool. It has no incremental comparison. Its speakers may overlap with earlier experiments.
