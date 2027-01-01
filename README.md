# NoSpoil

**Offline subtitle timing · 0.5.0 · Windows x64 offline edition**

NoSpoil lets an editor split a subtitle at the instant an answer is spoken. Viewers start with Original. Timing suggestions have no authority to change playback. Use media and tracks you have permission to process.

## Try the local application

Open `build/desktop/index.html` in Chrome or Edge, or run `build/desktop/NoSpoil.cmd` for an Edge app window. An extracted desktop archive has these files at its root. It needs no server or Python. A browser with a compatible decoder is required. Work in a private local folder. Browser history, OS recents, downloads and synced folders are managed outside NoSpoil.

1. Open a local video and an SRT or WebVTT track. Confirm the edition, audio language and caption language. Mark forced and accessibility tracks protected. When a native caption track is showing, NoSpoil pauses its external display.
2. To edit, choose Editor and acknowledge the future-dialogue warning. Pick a cue and the first word of its second part. Enter the absolute time in seconds or use the playhead. The optional waveform accepts short clips. Check all names, labels, phrasing and the reading-rate result. A numeric mark is your assertion of timing.
3. Compare A and B, approve or keep the source, and lock accepted choices. Save the project separately before changing files or closing. A project includes edition metadata and editing history. To resume, load the same media, track and edition first.
4. Return to Viewer. Select Conservative for approved splits or Custom for tighter limits. Press **Alt+O** to restore Original and clear the offset. Preview keeps individual cues unchanged when a tighter reading limit blocks them. Resolve conflicts before export. Positive offset postpones captions. Negative offset exposes them earlier.
5. Export writes a separate browser download. Verify the proposed name in the editor and keep the source. For fail-if-present writes use the CLI. In VLC choose Subtitle → Add Subtitle File, then Subtitle → Sub Track to return. Seek back to the beginning of the cue after switching. Confirm the text reappears.

The manual companion has its own start and pause controls. Synchronise it yourself. Other players can show their own captions first. This app does not connect to streaming sites. Creators can open their own authorised YouTube caption file and download a revised copy. There is no upload or account access.

## Automatic detection in the editor

Select **Find possible reveals** after opening the editor. The detector scans an English track for answers to earlier questions. It checks eight earlier cues by default. Two-cue mode narrows the search and checks eight cues before showing a proposal. The raw CLI can still report a previously disclosed answer with a shorter window. The scanner skips many descriptive replies, so it can also miss real answers. The optional **Check pauses in this clip** setting uses locally decoded audio up to 180 seconds and 32 MiB. A pause is an estimate. It may come from a different speaker, effect or word. Text alone never supplies a time.

Use **Next suggestion**, **Try suggested split** and **Compare A / B** to check a proposal. Only **Approve split** changes the project. Dismiss hides a suggestion until the next scan. Lock a cue to keep its current decision across scans. Changing files, edition, speed or language clears the scan. Viewer mode clears the queue and starts with the original track on a fresh load. The optional detection report contains cue numbers, timing and rule decisions without dialogue. It is still private viewing information.

The jobs archive includes an offline command for mono 16-bit PCM WAV aligned to video time zero. Use a WAV sampled at 8–48 kHz divisible by 50. The optional last command requires the pinned English pack, VAD and Python speech dependencies. Omit `--retry` to keep a single recognition pass. All results require review.

```powershell
./nospoil.exe detect example.srt 8
python detect.py example.srt --wav example.wav
python detect.py example.srt --wav example.wav --packs ./weights --retry
```

## Recovery and review

Opt in to a timing copy in the editor to recover after a reload. Reopen the matching clip and track, confirm the edition and restore the timing copy in the same tab. This stores identifying metadata, marks and editing history in session storage. Media and dialogue are excluded. Browser session restoration may retain this data. Clear the session to discard it. Always save projects separately. Use `nospoil audit INPUT PROJECT REPORT.json` for a separate decision report.

## Optional Windows jobs helper

Extract the jobs ZIP to its own folder and run `python workbench.py` there with Python 3.13 and Tk. Folder export supports planning, running, cancellation and resume. Repeated track bytes are reported against the first matching item. Each edition keeps its own project. Windows closes temporary CLI outputs on termination. Check the destination before resuming any interrupted job.

Choose one of 73 speech languages or **Telugu + English**. These are model routes. Accuracy is unqualified. Select **Telugu** or **Telugu + English** to use the shared Telugu pack. For a second English pass also install the English pack. An optional explicit download command is listed below. Removing that pack affects both modes. A mixed draft needs both scripts. If the first pass misses one, the worker retries speech regions in memory and converts times back to the source clock. If either script is still missing, it leaves the file alone. Script presence alone cannot establish the words are right. In the editor, Telugu script anywhere in a track protects it against English timing suggestions and splits. Draft text correction is still available.

From the extracted jobs directory with a local model and VAD in weights, run

```powershell
python draft.py clip.wav clip.draft.srt --lang mixed --packs ./weights
```

Speech is an experiment. It requires a separate TinyASR 0.3.0 environment with PyAV 19.0.2 and NumPy, plus local weights and VAD matching the model card. These are excluded from the ZIP. Install or remove a verified local copy under `%LOCALAPPDATA%\NoSpoil\models` from Draft captions. Use trusted files of at most 180 seconds and 256 MiB. Review each generated `.draft.srt` in the editor. Undo mistakes before saving a correction plan. To keep the revision record, place the original words JSON beside the draft and run `python correct.py sample.draft.srt plan.json revised.draft.srt` with a new destination. Check both outputs after interruption. Corrections invalidate prior word timing.

## Reproducible Windows commands

Run from the source directory in PowerShell with Rust 1.101.0 stable, target wasm32-unknown-unknown and Python 3.13 for packaging. Cargo uses the checked-in lockfile. The initial fetch and toolchain installation need network access. Skip the first two lines when dependencies are already cached.

```powershell
rustup target add wasm32-unknown-unknown
cargo fetch --locked
cargo test --offline --locked
cargo build --release --offline --locked
cargo build --lib --target wasm32-unknown-unknown --release --offline --locked
python tools/notices.py
python tools/package.py
./target/release/nospoil.exe --help
./target/release/nospoil.exe inspect fixtures/witness.srt
./target/release/nospoil.exe analyse fixtures/witness.srt
./target/release/nospoil.exe validate fixtures/witness.srt fixtures/golden.json
./target/release/nospoil.exe export fixtures/witness.srt fixtures/golden.json build/witness.nospoil.en.srt
./build/desktop/NoSpoil.cmd
```

The export command intentionally fails on a second attempt at the same destination. Use a new name. To create your own project use `nospoil project input.srt edit.json cut-a en 1:4:15100000`. This selects cue 1, starts the answer after four whitespace-delimited words, and sets a mark at 15.100 s. Use one token per edit. For a byte-identical copy use `nospoil original input.srt copy.srt`. Times are signed integer microseconds.

For a review example run `nospoil evidence fixtures/witness.srt fixtures/witness.words.json fixture-v1`. In the editor open the witness track, set Edition to `fixture-v1` and load the same JSON under **Word matches and drift**. The sample uses constructed word times. It shows a 15.090–15.110 s onset range under the standard reading profile. No time is entered automatically. Confirm against audio and check the active speed before approving.

`nospoil batch DIR plan` previews outcomes for one directory. Place an approved project at `movie.srt.nospoil.json` to use it with `movie.srt`. Without a matching project the operation copies Original. Run with `run`, then use `resume` for content-identical completed items. Create `.nospoil-cancel` inside DIR to stop between items. Clear that marker before resuming. No recursive scan. Exit codes are 0 success, 1 fatal, 2 partial and 3 cancellation. Errors contain a reason and corrective action. Keep individual exports on volumes supporting hard links. A leftover .part after abrupt process death should be inspected and deleted privately.

## Limits

* SRT and WebVTT use UTF-8 and support BOM, LF and CRLF. Complex tags, settings, overlaps, sound cues, multiline cues and non-ASCII text stay protected. The preview displays markup literally. ASS/SSA supports CLI inspection and original copy only. No TTML, bitmap, embedded track extraction or transcoding.
* English ASCII manual editing only. No qualified ASR pack or automatic reveal treatment. The local pack panel checks integrity in memory. The shipping CLI returns missing_model. The separate lab transcription workflow requires manual correction. Detection is experimental. Known limitations include indirect jokes, wrong speaker inference and misleading pauses.
* File identity uses a full subtitle digest. The viewer checks selected media size and three sampled regions on project reopen. It cannot prove edition equivalence. Confirm the cut yourself. No recovery claim for streaming services, live captions or device loss.
* The packaged extension opens a separate file workspace. Close the tab to stop. It has no host permissions or background process. No browser store submission. Plug-ins are separate experiments.

See [current checks](STATUS.md), [compatibility](docs/compatibility.md), [reproduction](docs/testing.md), [contracts](docs/contracts.md), [research](research/G0-2026-12-31.md) and [security](SECURITY.md) in the source tree. Original code is offered under MIT. See NOTICE.md and sbom.json for Rust dependencies. Research tools and weights are separate.

## Additional languages and automatic lookup

The editor lists more than 190 language tags and labels scripts separately. It can flag a possible answer to a Telugu identity question for manual review. A label never approves a split. In the optional Companion extension, opt in to automatic lookup per attachment. It tries the readable player track first, then public sources. Keep the title private by using local files. See docs/companion.md for grants and provider details.

From the extracted jobs archive, the following optional command downloads the pinned Telugu pack and voice detector from Hugging Face. It sends no media. Change te to en for the English pass. Use status or remove in place of fetch to inspect or remove that managed installation offline.

```powershell
python pack_manager.py fetch "$env:LOCALAPPDATA\NoSpoil\models" te
```
