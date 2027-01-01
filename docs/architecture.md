# Architecture decisions

G0 decisions and their evidence live in [the research report](../research/G0-2026-12-31.md). This record describes the implementation.

1. Keep all schedule validation in Rust. Native callers use the library directly. The local page sends bounded JSON to a dedicated Wasm worker. A single worker owns each Wasm instance. Original can be rendered from the last parsed cue array after worker loss. No JavaScript approval can skip Rust validation.
2. Separate analysis from timing. Contextual features can suggest a word index. A manual mark is required. The review-only speech matcher rejects weak, missing, repeated and reordered evidence. It cannot authorise playback. No inferred future text appears in viewer UI.
3. Keep source bytes and interval changes separate. SRT numbering and unsupported metadata are protected. Exports reparse and compare every scheduled span. Atomic CLI creation uses synced sibling bytes and a no-replace hard link. Browser download handling belongs to the browser. Optional per-tab timing history uses sessionStorage with explicit consent and matching source checks. Clear session removes it. The offline editor has no native messaging. Companion can request a separate optional helper. The Python jobs window starts only from a local command.
4. Use an app-mode browser window for Windows experimentation. Avoid a second native decoding stack until platform-specific access and accessibility are verified. Browser controls in the offline editor have no site privileges. Companion can request access on demand. Host helpers are isolated, independently removable trials.
5. Use MIT for the original implementation. Research bindings, model packs, voices and third-party binaries are excluded from distribution. Pinned Cargo sources and notices are separate from the model inventory.
6. Retain Rust unless an identical Blood workload passes B01–B03. A short synthetic benchmark cannot justify a cross-language dependency. No tested platform warrants changing Original as default.

7. Detection v2 uses complete local source cues and bounded prior context. It emits review decisions separately from project marks. The optional speech subprocess accepts local PCM and sends recognised tokens over stdin for Rust validation. A pause alone cannot establish word identity. Probability remains null and no trained model has been promoted.
8. The local renderer yields to a visible native caption track. Repeated clock disagreement pauses the player and restores Original. The owned-page adapter exposes a bounded generation-aware look-ahead queue for separately authorised streams.
9. Use a deterministic Windows GNU linker timestamp for native reproducibility. Keep distribution resources explicit and compare independently rebuilt archives, including the native executable. Evidence logs and the private source snapshot have separate digests.

10. In 0.4.0 the English review queue checks prior disclosure with eight cues even when the initial scan examines two. The raw native comparison remains available. Reject unqualified classifier scores. A matching selection never directly creates a mark.
11. The optional mixed draft uses a single pinned Telugu model and in-memory speech regions. Region boundaries depend on silence. No reference words or language-switch times are supplied at recognition. Script runs are observations. Latin script alone gives no reliable distinction between Romanised Telugu and English. A manual phrase mapping supports listening only. Keep all scheduling authority in Rust.
12. Windows jobs request below-normal CPU priority for transcription and batch work. The local service candidate for Kodi binds a file choice to the movie metadata, sampled content and complete subtitle bytes. It cannot establish that a given external file belongs to the correct edition.

## 0.5.0 · automatic lookup boundaries

Opt-in attachment checks an enabled player track locally. If unavailable, public providers receive the title and language as required by their individual APIs. Publisher lookup uses a static title table. The live clock, cookies and player URL are excluded. Optional file origins are checked before automatic reads. The helper and keyed services remain manual. An exact normalized title, year or identifier filter and coarse duration checks precede display. Tokens invalidate late responses on changes, including episode switches. Automatic file selection never starts display or approves timing.

Language tags describe user selections. Script recognition runs in the editor and independent of the speech runtime. The approved timing policy remains English-only. Speech-pack lookup resolves a pinned digest and requires runtime confirmation of the requested language. An explicit fetch command stages both downloads and verifies each before installation. The main application stays offline.

## 0.6.0 · review queues and speech isolation

The editor runs the multilingual scan separately from timing proposals. It stores cue IDs and reason codes. It consults the current cue and earlier text, checking only timing overlap against later cues. Terms are ephemeral and cleared when switching tracks or leaving the editor. The queue has no approval operation and does not feed timings into Rust. The English review engine retains the existing controls. No-language-model fallback checks repeated question frames in language selections without a dictionary. A phrase search can flag a first mention in any selected language. These mechanisms can overflag names and underdetect paraphrase, implied answers and irony.

A Companion attachment now discards results from a changed connection and aborts pending public fetches when the selection changes. If the clock becomes stale the extension drops the attachment instead of continuing to display its last sample. Stopping cannot recall a network request already received by a service. Neither the clock nor the captions are written into a provider lookup.

The pinned CTC pack is optional and installed separately from TinyASR. The worker accepts a second pass only on short Telugu regions. It preserves Latin runs and checks for overlap again after replacing any tokens. Transcription never becomes an automatic timing approval. The short English stream retry checks two offsets after an empty file inference. Long recordings continue to use region-based processing.

The Debian package is a CLI-only target. The offline container builds from the lockfile and vendored dependencies. The disposable installation root inherits package dependency records from the Debian 13 container and runs the CLI against that container's libraries. Notice and dependency files ship with the package, including notices inside the Debian copyright file.


## 0.7.0 decisions

* Normalize text only for matching. Highlight grapheme clusters in the original cue. Compare candidate phrases with at most 32 earlier cues and require Mixed mode for cross-language kinship equivalence. Built-in patterns and user phrases return cue IDs and reasons. A flag cannot approve a mark.
* A new scan replaces the previous worker. The editor terminates the worker on session changes, ignores stale responses and strips the temporary mark on dismissal. Small jobs up to 128 cues run locally without a worker startup.
* Preserve fetched subtitle bytes. Attempt a bounded compatible SRT copy only if the normal parser has refused the input. Both paths use the same WebAssembly validator. Ambiguous encodings need a manual choice. Compatibility does not change duration matching or add permission for a source.
* The continuous draft collector finalizes after 225 seconds when at least a second of near-silence is available. At 285 seconds it can force a boundary to stay within the preview limit. Offset words using cumulative 16 kHz samples, and record forced cuts separately. Do not send late recognition to the player.

## 0.8.0 decisions

Playback compares fresh frame timestamps only. A seek, pause, speed change or emptied player resets the observations. Expired frame data and repeated frame numbers use the media element clock. A first contradictory frame cannot paint an untrusted timestamp. A second valid discrepancy above 250 ms pauses the player and restores Original.

The delayed speech command requires explicit consent and a local PCM pipe. One consumer owns the recognizer. The capture side queues at most twenty 100 ms packets without waiting for inference. Batches consume only available packets and preserve sample order. Overrun errors stop the session. Replaceable hypotheses remain separate from committed draft text and never enter the timing engine. Two decoder threads are used in the measured build.

Mixed mode requires sustained Latin evidence and Telugu words. On short clips where a Telugu-only result leaves an uncovered margin, the optional English pack rechecks it with shifted boundaries. Matching words and compatible times may produce a review draft. Never replace a recognized Telugu span to force a switch.

## 0.8.1 decisions

The editor retains a deny-by-default network policy. Clicking **Find online** creates a separate local document. Only that window can send the editor an import request. A replacement needs confirmation when a track is loaded. The editor reparses the chosen bytes with its existing worker. It does not pass a video, filename, playback history, player URL or prior captions to the finder.

The local catalog launcher is optional. It binds an ephemeral port to 127.0.0.1, uses a random session path, serves fixed assets, validates request origin and host, limits input size and simultaneous source operations, and disables access logs. The broker has no generic proxy or file operation. The provider selects download locations through a fixed Blender list, NASA catalog results or the existing subtitle broker. Its default mode declines keyed operations. It cannot be used as a shared server. Exiting the process closes the listener.

Follow is a separate operation gated by explicit permission and the tab action. [Chrome activeTab](https://developer.chrome.com/docs/extensions/develop/concepts/activeTab) grants temporary access to the selected tab. A bounded walk at attach time can reach same-origin documents and open shadow roots. Subsequent samples verify the original document, URL, title, media element, resource and duration. No new site grants. A missing or ambiguous player requires manual selection by starting the intended video or an independent clock.

An additional short-opening retry in Jobs is available only after the earlier mixed methods have declined. It requires a unique pause, consistent English and Telugu readings, preserved digit content and samples above the activity threshold inside both English timing estimates. The estimates remain unverified. Words cannot trigger a timing change.

## Single-pass speech drafts

Jobs 0.8.2 adds an explicit --phrases switch to the PCM reader. The ordinary preview still uses the native incremental API. Both share the same capture queue and stop on overrun. The slower-CPU option calls the pinned file decoder on in-memory float PCM with one thread, without writing audio. Boundaries use 20 ms frames. After at least half a second, eight consecutive frames with peaks at most 64 in signed 16-bit units end a segment. At three seconds (5.6 for Telugu), minimize the largest peak across a 120 ms window near the end. Carry every remaining sample to the next phrase and count that cut as forced. The sample offset determines timestamps. Only zero-valued segments bypass inference. Neither path applies edits. The new mode exchanges revisable drafts for bounded phrase context and may lose words at cuts.
