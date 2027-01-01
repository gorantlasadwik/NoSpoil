# NoSpoil

**Subtitle timing · 0.8.1 · Windows x64**

NoSpoil lets an editor split a subtitle at the instant an answer is spoken. Viewers start with Original. Timing suggestions have no authority to change playback. Use media and tracks you have permission to process.

## Find subtitles online

**Open track** works without a connection. **Find online** opens a separate search window inside the editor. Enter the title or IMDb ID manually. The Subtitle DB also accepts a title followed by S01E02. Choose a language and source, confirm you have permission to share the query, then choose **Search** for a list or **Auto-fetch** for an exact match. Selecting all five public sources shares the query with multiple services. These companies can see network metadata. No video, local filename or playback position is needed.

Check the release, cut, credits and language before selecting **Use in editor**. Opening a replacement discards unsaved edits after confirmation. Save the original separately if needed. Closing lookup clears the search. Captions start on Original and can contain spoilers.

For the widest desktop access, use **Online lookup.cmd** with Python 3.13 in the extracted desktop folder. The launcher opens the editor in a browser and keeps a private server on this computer while its terminal stays open. Do not share the session URL. Stop it with Ctrl+C. The Subtitle DB and Wikimedia Commons can work directly in the browser. The launcher adds access to Internet Archive, NASA and Blender when browser file permissions prevent direct downloads. A live internet connection is required for catalogs.

OpenSubtitles and SubSource need provider keys. For manual access only, set OPENSUBTITLES_API_KEY or SUBSOURCE_API_KEY privately in your own process environment and run `python -I -B catalog.py --keyed` in the extracted desktop folder. Never enter credentials into a title or share them in reports. Provider quotas apply. The default launcher excludes these requests.

## Try the local application

Open `build/desktop/index.html` in Chrome or Edge, or run `build/desktop/NoSpoil.cmd` for an Edge app window. An extracted desktop archive has these files at its root. It needs no server or Python. A browser with a compatible decoder is required. Work in a private local folder. Browser history, OS recents, downloads and synced folders are managed outside NoSpoil.

1. Open a local video and an SRT or WebVTT track. Confirm the edition, audio language and caption language. Mark forced and accessibility tracks protected. When a native caption track is showing, NoSpoil pauses its external display.
2. To edit, choose Editor and acknowledge the future-dialogue warning. Pick a cue and the first word of its second part. Enter the absolute time in seconds or use the playhead. The optional waveform accepts short clips. Check all names, labels, phrasing and the reading-rate result. A numeric mark is your assertion of timing.
3. Compare A and B, approve or keep the source, and lock accepted choices. Save the project separately before changing files or closing. A project includes edition metadata and editing history. To resume, load the same media, track and edition first.
4. Return to Viewer. Select Conservative for approved splits or Custom for tighter limits. Press **Alt+O** to restore Original and clear the offset. Preview keeps individual cues unchanged when a tighter reading limit blocks them. Resolve conflicts before export. Positive offset postpones captions. Negative offset exposes them earlier.
5. Export writes a separate browser download. Verify the proposed name in the editor and keep the source. For fail-if-present writes use the CLI. In VLC choose Subtitle → Add Subtitle File, then Subtitle → Sub Track to return. Seek back to the beginning of the cue after switching. Confirm the text reappears.

The manual companion has its own start and pause controls. Synchronise it yourself. Other players can show their own captions first. This app does not connect to streaming sites. Creators can open their own authorised YouTube caption file and download a revised copy. There is no upload or account access.

## Automatic detection in the editor

Opening a track in the editor automatically scans for possible identity answers using 105 language rules and mixed dialogue. **Next flag** cycles through possible reveals. **Dismiss flag** drops the current one until the next scan. Earlier disclosures, uncertain answers, overlapping subtitles and accessibility formatting can suppress flags. The editor underlines a possible answer or a watched phrase. The underline leaves the text and timing untouched. A word can have different meanings in different scenes, and the scan uses only the previous 32 cues for repeat checks. This is a review aid. It will miss some reveals and flag ordinary dialogue.

For mixed captions choose the mixed language setting. In **Add a dialogue rule for any language**, give a question word and an answer opening in the script you use. Optionally exclude negations or other expressions. Separate alternatives with a vertical bar. These are literal phrases, up to 16 alternatives per field. For example, try **ఎవరు** and **మా**, with **కాదు** as the exclusion. Select **Scan dialogue**. The fields clear when you leave the editor or replace the track.

For other languages select the caption language. An additional check finds questions with a repeated opening and ending but a new expression in the middle. Use **Flag specific names or phrases** to highlight the first mention of up to 32 terms in any script. Press **Scan dialogue** after changing the list. Terms stay in memory and clear on leaving the editor or changing tracks. The flags never supply timestamps.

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

See [current checks](https://github.com/gorantlasadwik/NoSpoil/blob/v0.8.0/STATUS.md), [compatibility](https://github.com/gorantlasadwik/NoSpoil/blob/v0.8.0/docs/compatibility.md), [reproduction](https://github.com/gorantlasadwik/NoSpoil/blob/v0.8.0/docs/testing.md), [contracts](https://github.com/gorantlasadwik/NoSpoil/blob/v0.8.0/docs/contracts.md), [research](https://github.com/gorantlasadwik/NoSpoil/blob/v0.8.0/research/G0-2026-12-31.md) and [security](https://github.com/gorantlasadwik/NoSpoil/blob/v0.8.0/SECURITY.md) in the source tree. Original code is offered under MIT. See NOTICE.md and sbom.json for Rust dependencies. Research tools and weights are separate.

## Additional languages and automatic lookup

The editor lists more than 190 language tags and labels scripts separately. A label never approves a split. In the optional Companion extension, opt in to automatic lookup per attachment. It tries the readable player track first, then public sources. Keep the title private by using local files. See docs/companion.md for grants and provider details.

From the extracted jobs archive, the following optional command downloads the pinned Telugu pack and voice detector from Hugging Face. It sends no media. Change te to en for the English pass. Use status or remove in place of fetch to inspect or remove that managed installation offline.

```powershell
python pack_manager.py fetch "$env:LOCALAPPDATA\NoSpoil\models" te
```

## Optional Telugu second pass

From the extracted Jobs directory use a separate Python 3.13 environment with the TinyASR dependencies above. The two fetch commands contact Hugging Face to obtain fixed, hash-checked model files. The application sends no media. These optional packages are excluded from the release.

```powershell
python -m pip install --only-binary=:all: sherpa-onnx==2.0.4 sherpa-onnx-core==2.0.4
python pack_manager.py fetch "$env:LOCALAPPDATA\NoSpoil\models" te
python pack_manager.py fetch "$env:LOCALAPPDATA\NoSpoil\models" te-ctc
python workbench.py
```

Select **Telugu + IndicConformer** to compare two local decoders. **Telugu** keeps the single-model path. The second pass preserves the opening from TinyASR. It tries a Telugu CTC model to fill likely omissions in short turns when timestamps agree and the new text contains at least three more Telugu code points. Word boundaries are estimates. Check words, negation, punctuation, names and timing. Unconfirmed speech can be skipped. To remove the extra pack, select the combined mode and choose **Remove pack**. This leaves the primary Telugu model available.

## Debian 13 x86-64 CLI

From the build folder verify the separate package and install with the system package manager. This package contains the native command line application. It does not install a desktop viewer, player plug-in or speech engine.

```sh
sha256sum -c nospoil-cli_0.8.0_amd64.sha256
sudo apt install ./nospoil-cli_0.8.0_amd64.deb
nospoil inspect /path/to/track.srt
sudo apt remove nospoil-cli
```

To roll back, install a previously verified compatible local Debian package with `apt install --allow-downgrades ./previous.deb`. Preserve the project and source files separately.

For **Mixed + IndicConformer**, also install the English model. This mode checks Telugu spans separately and keeps the English pass. In the short-file and long-file command lines, add `--indic-packs PATH` to a Telugu or mixed draft. PATH is the verified folder containing model.int8.onnx and tokens.txt. For mixed CLI jobs, put the English and Telugu TinyASR weights together with vad.gz in the primary pack directory. An English clip of 30 seconds or less with no file-decoder output gets a local streaming retry. The retry requires matching words at two offsets before creating a draft.

## Delayed speech preview and language review in 0.8.0

For real-time PCM input only, run this from the extracted Jobs directory using the pinned local speech runtime. Use a real-time binary pipe from a source you have permission to process. The command cannot open a microphone, capture player audio or change subtitles on its own.

```text
python streaming.py --delayed-preview --packs PATH --language en
```

Supply mono signed 16-bit little-endian PCM at 16,000 samples per second. Only feed this command at playback speed. Output is UTF-8 JSON lines. Show the current delay_ms beside the words. Replace the entire provisional line on replace_preview, then clear it and append only the committed text on commit_and_clear_preview. A blank replacement clears the provisional line. The delay is measured from the last estimated word end. Heartbeats show processing_ms when no new text is ready. Preview text can change and can be wrong. No audio or captions are saved by the command. Keep its console and output private. Stop with Ctrl+C. A decoder overrun ends the run. Keep the original captions available.

For Telugu + English, an isolated acronym or a short loanword with a Telugu suffix may be insufficient evidence for a language switch. With both packs, the worker can recover a short English opening or ending outside the Telugu timing range when separate decodes agree. Check all names, numbers, script choices and boundaries. Single-word switches can be missed. Use the original track when uncertain.
