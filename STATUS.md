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
