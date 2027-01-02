# Public acceptance ledger

## Development branch · 2 January 2027

* T06 and T07 have [Settings placement and control checks](docs/streaming-services.md#actual-button-placement-on-authorized-players) in eight open-source player configurations. Five have an actual Settings trigger. The remaining three use other controls. These local tests include [fullscreen](docs/proofs/libraries.txt), [keyboard use and caption cleanup](docs/proofs/layouts.txt) and [removal while captions are visible](docs/proofs/removal.txt).
* T10 keeps all twelve commercial players independent. [Temporary tab activation](docs/proofs/extended.txt) passed on twelve public pages in Chromium and Edge. [The YouTube title workflow](docs/proofs/open-film.txt) fetched an open film's public SRT and scanned 81 cues per browser. No authenticated player control has been verified. See the [GitHub audit](research/extension-audit.md).
* G5 and G6 remain open for approved provider playback and distribution review. The human evidence needed for automatic timing has not changed. These test totals do not supply an overall release percentage.

## 0.8.2 · 1 January 2027

T08 and PF04 improved on logical CPU 19. Three paced dense phrase runs returned the 256 scripted words each time. The earlier mode still failed with decoder_overrun. [Per-word measurement](evidence/release-082.json) · [Acoustic cases](evidence/phrase-adverse-082.json) · [Steps](docs/testing.md#reproduce-082).

On [71 Telugu recordings](evidence/phrase-te-082.json), the incremental preview had 32.43% word error and the original three-second phrase window had 36.76%. [Allowing 5.6 seconds for Telugu](evidence/windows-short-082.json) reduced that to 33.78%. On [172 other recordings](evidence/windows-extended-082.json), the three-second and 5.6-second phrase windows scored 26.37% and 23.92% respectively. These are unpaced read-speech tests on earlier development examples. Short segments can break words and lose context. Use a reviewed transcript for timing.

PF05 has a separate [accelerated two-hour sample](evidence/endurance-082.jsonl) with 144/144 targets, 336 forced cuts, 125,026,304 bytes peak sampled RSS and 3,608,576 bytes growth from input minute 15 to 120. The replay took 94.27 seconds. The earlier real-time trial only covers incremental decoding. T09 and PF06 include [worker cancellation](evidence/cancel-082.jsonl), [long-file output](evidence/film_test-082.txt), [pack installation](evidence/indic_test-082.txt), [batch jobs](evidence/workbench_test-082.txt) and [mixed numeric rollback](evidence/number-082.jsonl).

G6 remains open for independent timing annotations, audience and accessibility trials, authorized provider access, target hardware and signed distribution. Keep Original selected. No automatic timing, new platform grants or model changes.

## 0.8.1 checks · 1 January 2027

* T03 to T05 retain the 289 authored regression cases. [Mixed drafts](evidence/mixed-081.jsonl) now cover every splice in the 78 repeated and 20 extra examples. No mixed drafts in 172 Telugu and 30 English controls. See the [additional cases](evidence/controls-081.jsonl) and the [worker comparison](evidence/number-081.jsonl). No independent ground truth for films.
* T06, T07 and T10 cover [ordinary video](evidence/companion-chrome-081.txt), [same-origin embedded playback](evidence/companion-msedge-081.txt), [safety fallback](evidence/clock-081.jsonl) and [declined origins](evidence/rights-081.txt). Protected providers still need authorization.
* T08 tested a [live local pipe](evidence/pipe-081.json). The [constrained processor failures](docs/dense-08.json) preclude dependable real-time use. T09, T11 and T12 include [cancellation](evidence/cancel-081.jsonl), [new lookup](evidence/finder-081.txt), [launcher](evidence/catalog-live-081.txt), [Windows](evidence/journey-081.txt) and [extensions](evidence/extension-081.txt). Earlier T01 and T02 playback fixtures remain unchanged.
* Review [reproduction steps](docs/testing.md#reproduce-081) and [open limits](evidence/incidents-081.md). Observed scope remains narrower than G6 production qualification.

The [Windows endurance trial](evidence/endurance-081.json) recorded 72,000 packets, 31 stream rotations and all 144 expected targets in 120 minutes. Sampled RSS peaked at 137.52 MB and fell 0.87 MB from minute 15 to minute 120. The sparse replay met the processing and memory targets. P95 last-word commit delay was 3.20 seconds. No live promotion. [Raw observations](evidence/paced-120-081.jsonl) · [Build checks](evidence/rebuild-081.txt) · [Three-host application CI](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53127670962).

## 0.8.0 checks · 1 January 2027

* T03 and T05 have [289 authored dialogue cases](evidence/release-08.json), including [64 more development controls](tests/context08.mjs). [Mixed recognition](evidence/mixed-08.jsonl) covers 78 repeated splices, 20 new combinations and 60 single-language controls. Independent labels, fluent assessment and natural mixed-language speech remain outstanding.
* T06 and T07 cover [fresh and stale clocks](evidence/clock-08.jsonl), [Edge](evidence/playback-edge-08.json) and [Chrome](evidence/playback-loaded-08.json). Each had 1,100 transitions with no missing observations. [VLC restoration](evidence/libvlc-08.txt) also passed.
* T08 has a [five-minute 0.8.0 replay](evidence/paced-08.jsonl) and a separate [packaged PCM test](evidence/pipe-08.json). The longer synchronous results below are historical. No new two-hour or low-end device qualification is claimed.
* T09 to T12 include [five cancellation points](evidence/cancel-08.jsonl), [restricted origins](evidence/rights_test-08.txt), [the offline Windows journey](evidence/journey-08.txt), [extension upgrades](evidence/extension-08.txt) and [Debian](evidence/debian-08.txt). No new site privileges. [Limitations](evidence/incidents-08.md).

# NoSpoil 0.7.0 · acceptance as of 1 January 2027

The manual local path works from open through export and restoration. All twelve PRD scenarios now have a passing route within the specified test environments. T08 uses a constrained virtual machine. T12 covers the listed packages and plug-in versions. This count measures scenarios, each of which covers a different amount of work. It cannot establish a product completion percentage.

|Scenario|Evidence in the source bundle|Remaining limits|
|---|---|---|
|T01 · local pass|rust-07.txt, linux.txt and journey-07.txt show a single boundary at 15.100 s with the expected bytes.|Constructed witness example.|
|T02 · local pass|rust-07.txt covers late and missing onset, strict export and reading limits.|User must establish onset.|
|T03 · local pass|rust-07.txt, precision-revised.json, detection-context.json, detection-score.json and detection-ui.txt cover the paired context and known-answer control.|No independent held-out estimate. The compact classifier failed negative controls.|
|T04 · local pass|rust-07.txt, resilience-latest.log and journey-07.txt cover labels, overlapping and protected tracks.|Human accessibility review pending.|
|T05 · local pass|phrase-tests.json covers 16 phrase cases. languages.txt preserves 12 examples, including Telugu, mixed speech and reordering.|Conservative refusal. No multilingual editing qualification.|
|T06 · local pass|player-boundary.txt and companion.txt. In Chrome or Chromium and Edge, checked 15.099 and 15.100 s while paused, three rates, rewind, native deference and changed episode. Also see host-recovery-07.jsonl and mpv.txt.|Desktop and ordinary authorized video only. PF03 contention and the full host matrix are separate outstanding issues.|
|T07 · local pass|chrome-removal.txt, companion.txt, resilience-latest.log and host-recovery-07.jsonl. Removed a temporary extension during playback, withdrew Companion authorization mid-cue, killed a local worker and restarted mpv and LibVLC.|Ordinary HTML video and desktop fallback. LibVLC requires a reseek. No controlled-host certification.|
|T08 · scoped pass|acoustic-07.json, continuous-07.jsonl, slow-07.jsonl and endurance-07.json. Two 120-minute paced replays, including a quarter-CPU, 1 GiB Linux container on a separate host. No automatic edits. Each detected all 144 target openings. Speech over music had one word error in the Windows file probe.|Sparse repeated fixtures. Linux memory peak is sampled. Maximum input lag of 22.91 seconds prevents live promotion. A physical low-end device remains untested.|
|T09 · local pass|cli-06.txt, library.txt, rust-07.txt and jobs-sdk.jsonl cover malformed files, edition conflicts, injected storage failure, interruption and retry.|No real full-volume claim.|
|T10 · local pass|rights-live.txt, rights-06.txt, companion.txt. A public signed-out YouTube terms page returned HTTP 200. No site code or provider attempt. Manual clock offered. Intercepted six blocked origins in each browser with explicit test grants.|This tests denial on an unapproved service. No logged-in account, protected content or partner approval.|
|T11 · local pass|privacy06-07.txt, recovery.txt, jobs-sdk.jsonl. Unique file and dialogue canaries, local CLI cancellation, no orphan stages, preview and saved diagnostics, browser request and WebSocket observation and session clearing.|Application-level check in offline browser profiles. Edge internal requests classified separately and checked for leaks. No machine-wide crash or traffic audit.|
|T12 · scoped pass|journey-07.txt, extension-07.txt, debian-07.txt and [fresh Windows upgrade](https://github.com/gorantlasadwik/NoSpoil/actions/runs/53118623505/job/164488546628). Real 0.6.0 packages, install, upgrade, rollback, native registrations, removal and retained files. See vlc-07.txt, mpv-07.txt, kodi-07.txt, jellyfin-07.txt and plex-07.txt. Plex passed with separate directories and time to refresh.|Unsigned archives. Hosted runner uses MSVC. Released Windows GNU binaries separately tested on the local host. Debian CLI uses a disposable installation root. No store or platform-wide certification.|

## Release boundaries

G0 decisions are recorded. R01 user evidence is pending. G1 has local Windows and Linux container byte parity. G2 has synthetic controls, native Telugu benchmarks and unqualified mixed speech trials. G3 is a Windows offline edition with a separate optional jobs window. G4 and G5 provide isolated player and browser experiments. G6 has preservation, accessibility, live and emulated mobile trials. No automatic promotion, provider grant, signing or store submission.

The first outstanding research dependency is a consented user sample. E01 requires independent annotations and held-out material. E02 and E03 require participants. Automated arithmetic checks do not supply those observations. Keep Original selected. See [measurements](evidence/SUMMARY.md), [compatibility](docs/compatibility.md) and [verification commands](docs/testing.md).

## Addendum for subtitle availability

The optional [companion](docs/companion.md) and [source decisions](research/subtitle-sources.md) extend the independent playback route. Five public sources have live file evidence. Two keyed providers have incomplete evidence. The jobs CLI also wrote a sparse 91-minute local SRT with valid time order. This does not change provider approval or the G5 and G6 partner gates. No universal catalog, accurate automatic timing or unbounded downloads are claimed.


## Additional G6 evidence

- G2 and G6 language checks include 225 authored regressions, 412 Telugu clips, 78 artificial bilingual splices and 60 unilingual controls. A writing-system match can be misleading. Human calibration and fluent-reader review are outstanding.
- The editor tests cover keyboard-only approval, narrow and enlarged text, protected tracks, review dismissal and disposal of delayed worker responses. Accessibility tools flagged no violations in five tested states. Actual participant studies remain open.
- The live pilot records timing, memory, backpressure and recognition mistakes. There is no live intervention or automatic entitlement to retime. Mobile evidence is Chrome touch emulation and reload only. Separate Netflix, JioHotstar, Prime Video and YouTube refusal checks leave the native player alone. Provider access, creator authorization and physical target devices remain outstanding.


## Local verification after v0.8.2 • 1 January 2027

| PRD section | Verified in the unpublished working tree | Remaining gate |
| --- | --- | --- |
| G3, G4, T01, T02, T09 | [Isolated Windows journey](research/toolbar-local.md#local-windows-journey-and-private-viewer-checks) from upgrade through offline editing, export and paused LibVLC restoration in 128 ms, rollback and removal. | One Windows machine. PowerShell 5.1 child lacked Get-FileHash. PowerShell 7 passed. Signing and deployment remain open. |
| R01, D01, E01–E03 | [Interview and viewer protocol](research/viewer-protocol.md), offline response form, schedule and validation, independent annotator round trip and two-way interval test. | No consented user sample or independent held-out labels. No default timing changes. |
| N02, L02 | [Family and role tests](research/toolbar-local.md#language-and-failure-analysis) 64/64 detected and 0/212 controls. Broader challenge 12/12, five recovered boundaries, no alerts on 36 ordinary and repeated cases. Added 20 highlights and 43 separate controls. | Authored development data only. More independent multilingual and acoustic evidence needed. |
| N04 | [Prefix diagnostic](research/toolbar-local.md#n04-experimental-scores) with five grouped folds and 30 before/after records per model. | Prefix features raised 10 false alerts on 24 ordinary stress cases. Research only. No listener calibration. |
| N01–N03, T03–T05 | [Automatic review results](research/toolbar-local.md) include the two- and eight-cue WASM agreement check, earlier-answer veto, Telugu, location and phrase highlights, protected input and stale worker handling. | Development examples only. Need independent multilingual evaluation, N04 calibration, timing and reading outcomes. |
| AD02, WEB02–05, T06–T07 | Five actual player libraries on owned fixtures in two browsers. Button placement, original Settings function on Vidstack, open and owner-projected closed toolbar, removal, Windows minimize, fullscreen and restoration checks. | Individual production interfaces need permission and real-host testing. |
| G6, P04 | [Browser accessibility and resume](research/toolbar-local.md#accessibility-and-background-recovery) covered two browsers, six keyboard and axe scans, page freeze, pressure notification, fullscreen, 64 px text and directional controls. | No physical low-memory TV or mobile device. Human evaluation open. |
| YT02 | [External YouTube embed](docs/youtube-local.md) live official sample, local track, clock, pause, resume, stop and separate review tested on Chrome and Edge. | No watch-page modifications. No universal ad synchronization, caption precedence or fullscreen support. |
| YT02, T10–T12 | [Six service decisions](research/companion-platforms-local.md), native browser menu and manual window on intercepted labels. Verified title route on six public documents twice per browser. Three isolated builds passed lookup and offline English and Telugu review. | No direct Settings control or playback agreement on the six live services. Retain the publication hold. |
| G2, N04 | [Role at end of line](research/toolbar-local.md#recognition) recovered 24/24 exact authored highlights with 0/147 control alerts. | No independent multilingual accuracy, human onset data or timing promotion. |
| T01, T09 | [Real file replay](research/toolbar-local.md#real-subtitle-file-replay) covered 22 public files in both browsers. Four blank Persian entries skipped only in the compatible copy. All originals byte-exact. | One film, 21 distinct files, no independent labels. |
| G5, T10 | [Controls](research/toolbar-local.md#controls) covered 22 gear label changes and local resynchronization on six intercepted routes per browser. | Site players with verified service-owned Settings integration remain 0/6. |
| AD01–AD04, G5 | [Owner SDK and packaged player](docs/player-owner.md) passed Settings adjacency, media ID, native precedence, clock, fullscreen, permission withdrawal, keyboard, removal and six automated accessibility checks. | No provider approval, no external player certification. |
| WEB01–WEB03 | [Temporary grant recovery](research/toolbar-local.md#recovery-after-temporary-access-loss) passed without automatic sharing after browser reactivation. | Title-only mode continues on six services. |
| G2, G6 | [First-person answers](research/toolbar-local.md#first-person-answers) reached 50/50 authored spans and 0/283 control alerts. | No independent accuracy results or eligibility for default edits. |
