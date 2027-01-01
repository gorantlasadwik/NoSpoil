# Local measurement summary · 1 January 2027

Windows 11 x64 build 26300 on one i7-13700H machine. All release thresholds remain targets. See docs/testing.md for commands, exact methods and scope. See STATUS.md for external gates and missing checks.

|Budget|Observation|Scope|
|---|---|---|
|PF01|1607, 1024, 1035, 1045, 1036 ms|Five headless launches with ordinary OS cache|
|PF02|335.844 ms p95|30 in-process warm runs, 5,000 cues with lexical review and reparse|
|PF03|20 ms p95, 20 ms p99, 0 missed of 1,100, slowest seek 63.7 ms|DOM and video frame callback, 10 seeks. No screen scan-out measurement|
|PF04|See per-input measurements below|Synthetic, no qualification|
|PF05|Peak 144.62 MB, RSS change -18.29 MB|100 ms blocks, 120 one-minute sessions with a single reused recognizer, not an uninterrupted two-hour hypothesis|
|PF06|25.91 ms|Pre-cancelled batch through exit, no worst-case bound|

## Coverage

The latest run above is one headless sample. The earliest summary in playback-initial.log recorded zero misses. A separate run during sustained CPU work missed nine transitions between media times 93.80 and 94.84 seconds (playback-concurrent.json). Its p95 and p99 were both 40 ms among observed transitions. Frame callbacks and the DOM cannot distinguish skipped output from gaps in observation. The first instrumented run in playback-review.json captured 1,100 transitions and a 1,499.8 ms wall-time gap during the first 40 ms of media. On a later one-thread speech run, 720 s of audio were processed in 127.33418210037053 s. The player missed 0 of 1,100, p95 20 ms, p99 20 ms and slowest seek 47.1 ms. See playback-loaded.json and load-trial.json. A separate normal-priority 0.4.0 run missed one cue over a 211 ms callback gap. See playback-loaded-04-normal.json. The latest retry gives background jobs below-normal priority. The previous misses remain unresolved. No physical display qualification.

See jobs-sdk.jsonl for the bounded progress queue trial. That run cancelled a batch in progress and resumed all 100 items. No guarantee for termination during the disk commit.

## Live and offline speech

TinyASR stream processed 7,200 seconds of repeated synthetic English in 1199.9 s (RTF 0.167). Each one-minute region has three questions and three answers. Shortfalls against 360 expected occurrences each were 0 for “who” and 0 for “it”. This count can miss a deletion paired with an insertion. The slowest 100 ms push took 0.950 seconds. The opt-in real-time playback simulation in live.jsonl observed 1,612 and 6,768 ms delay from first word to committed caption. Live use is unqualified.

|Backend|Fixture|WER|CER|Trigger error ms|Load s|Decode s|RTF|Peak MB|
|---|---|---:|---:|---:|---:|---:|---:|---:|
|tiny|new|0.000|0.000|20.000|0.820|0.522|0.026|146.87|
|tiny|known|0.000|0.000|20.000|0.662|0.481|0.024|153.39|
|tiny|te|1.000|1.000|—|1.292|1.146|0.057|157.61|
|tiny|mixed|1.000|1.000|—|1.128|0.837|0.042|159.53|
|tiny|silence|—|—|—|1.056|0.099|0.005|159.53|
|tiny|quiet|0.000|0.000|60.000|1.129|0.596|0.030|145.95|
|tiny|noise|0.000|0.000|-100.000|1.176|0.733|0.037|150.02|
|tiny|rapid|0.000|0.000|—|1.024|1.632|0.082|151.72|
|cpp|new|0.000|0.000|-20.000|0.637|2.758|0.138|215.15|
|cpp|known|0.000|0.000|-100.000|0.215|2.828|0.141|216.29|
|cpp|te|1.000|1.000|—|0.205|14.723|0.736|240.51|
|cpp|mixed|0.857|0.595|—|0.210|3.136|0.157|241.99|
|cpp|silence|—|—|—|0.212|2.598|0.130|241.99|
|cpp|quiet|0.000|0.000|-20.000|1.073|8.663|0.433|215.13|
|cpp|noise|0.000|0.000|-20.000|0.555|7.931|0.397|215.18|
|cpp|rapid|0.125|0.138|—|0.418|12.317|0.616|239.48|
|faster|new|0.000|0.000|60.000|6.262|0.810|0.041|484.19|
|faster|known|0.000|0.000|60.000|0.359|0.758|0.038|493.49|
|faster|te|1.000|1.000|—|0.351|7.324|0.366|512.03|
|faster|mixed|1.143|1.000|—|0.362|9.783|0.489|552.84|
|faster|silence|—|—|—|0.358|0.663|0.033|571.27|
|faster|quiet|0.000|0.000|-2080.000|53.862|1.288|0.064|482.44|
|faster|noise|0.000|0.000|-2100.000|0.663|1.086|0.054|508.22|
|faster|rapid|0.375|0.362|—|0.575|5.785|0.289|508.22|

A dash indicates no measurable reference or no aligned suffix. Negative error means early display. Word and character error are ratios. A ratio may exceed one due to insertions. See research/model-card.md for pipeline differences. Low-volume speech is not a recorded whisper. Noise is synthetic. No automatic processing is enabled.

## Engineering decision

The stable-ts second pass on the matching English transcript reduced signed error from +60 to +20 ms for both ordinary-volume clips and −2,080 to +20 ms for quiet speech. On synthetic noise, error stayed at −2,100 ms. See second-pass.json. The isolated-region retry and 36 transfer examples are described in research/model-card.md. Script controls in script-comparison.json and script-trials.jsonl exercise 30 prompts. Context offered 12 of 15 scripted reveals and left all 15 known answers unchanged. The pause rule acted on all 30. Both used constructed groups. No human annotations or preference data. Original stays selected by default.

The direct Rust pipeline measured 30.32 ms p95 on the Linux job. Adding a Rust subprocess yielded 39.60 ms and adding the Blood validator yielded 41.68 ms. Keep the direct Rust implementation. A second hardware class is absent. Do not claim a speed advantage from the isolated parser.

## Detection v2 · development controls

These cases test automatic identification followed by a separate simulated editorial approval and real export. Predictions were saved before scoring. The same designed patterns informed the rules. No held-out claim or human judgment.

|Check|Measured|
|---|---|
|Text plus isolated pause|15 exports on 15 scripted reveals, 0 ordinary changes out of 15|
|Exposure if those proposals were approved|47040 to 50 ms, median absolute trigger error 10 ms|
|Earlier disclosure challenge, 48 cases|12 false alerts using two preceding cues, 0 using eight|
|Additional TinyASR sequence and timestamp requirement|12 offers on matched files, 0 on 30 swapped files|

The detector estimates a possible split. A pause can be unrelated to the answer. Speech verification is available only in the optional command. All 30 swapped files include the 15 ordinary controls. See detection-predictions.jsonl, detection-context-first.json, detection-context.json and speech-retry.jsonl.

Class prediction is separate from locating the boundary. On the 30 authored examples, the uncalibrated class heuristic abstained ten times and failed to classify any of the seven comic payoffs correctly. Macro F1 was 0.505. See detection-class.json. All eight early synthetic Telugu and mixed speech recognition retries had word error ratio 1.0. See te-retry.json. These failures block language or genre qualification.

The separate compact classifier diagnostic scored 0.222 macro F1 for line only, 0.722 for one prior turn and 0.630 for prior text without terminal punctuation. The contextual variant classified three of seven comic prompts correctly. A follow-up on 24 unrelated or unsafe replies flagged all 24 as nonordinary. The training set confounds preceding questions with reveals. Reject the learned model. See encoder.json and research/annotation.md.

### Adaptive endpoint trial

|Input|Words emitted|Exact sequence|Longest delay from first recognised word (ms)|Processing factor excluding pacing|
|---|---:|---|---:|---:|
|new|8|True|1544|0.1233|
|noise|8|True|1657|0.1262|
|quiet|8|True|2215|0.1673|
|silence|0|True|n/a|0.0557|
The 500 ms delay is a minimum buffer after the final word. An endpoint must also be observed. These short playback simulations do not qualify a live product.

## Baseline through 0.5.0

The table below preserves the single-pack baseline. The optional second pack and short-gap retry in dual-short.json yielded 34/248 word errors and 7 exact transcripts on the first 24, then 81/260 errors and 4 exact on the second 24 including 2 refusals. These constructed examples remain unqualified. See pack-languages.txt for 73 model routes and 10 checked language memberships, script-ui.txt for editor controls and companion-grant.txt for five public sources.

|Check|Initial|Revised|
|---|---|---|
|Unrelated responses, 21 new controls|19 alerts|0 alerts|
|Boundary index on 12 positive controls|11 correct|12 correct|
|24 constructed switches, 120 or 800 ms gap|13 both scripts, 41.13% WER|24 both scripts, 24.19% WER|
|24 extra switches, 0–240 ms gap|7 both scripts, 54.62% WER|20 both scripts, 39.23% WER|

Testing used 71 [OpenSLR 66](https://www.openslr.org/66/) read-speech clips from three distinct speaker identifiers. 71 drafts and 29 exact transcripts, WER 32.70%. Mixed examples use spliced synthetic English. On shorter gaps 4 refusals counted as deletions. A second-script start was within 150 ms of the splice in 6 cases. The two original synthetic speech files still produced no usable draft. The 16 phrase tests exercise constructed metadata. They cannot establish semantic equivalence.

Synthetic augmentation left 31 of 45 false predictions in the compact classifier. It remains off. Both Chrome and Edge withheld an already disclosed answer in short-context mode after an eight-cue check. The two-cue CLI experiment measures raw decisions. All estimates require review. See selective.json, detection-ui.txt, draft-check.json, phrase-tests.json, switch-transfer.json and research/model-card.md.

## 0.6.0 · optional speech review

The two paths use identical clips per row. The first two Telugu sets contributed to development. The third set used different speaker IDs after the spacing rules were fixed. Mixed examples combine native Telugu and synthetic English. Refusals count as deletions.

|Speech set|Clips|Baseline word error|Paired word error|Exact before → after|
|---|---:|---:|---:|---:|
|original|71|32.70%|21.08%|29 → 36|
|additional|31|21.97%|20.81%|9 → 11|
|third|31|31.82%|25.97%|12 → 11|
|overall|133|29.84%|22.09%|50 → 58|
|switch|24|13.71%|12.90%|7 → 8|
|transfer|24|31.15%|30.77%|4 → 4|

Word error and exact sentences can move in opposite directions. The three native groups total 697 words from 133 clips. Overall character error fell from 9.96% to 3.25%. These are read-speech trials. Script checks cannot validate meaning or translated reveal placement. See indic-final.json, indic-mixed.json and research/model-card.md.

### Single-core streaming checks

Each probe processes two hours of audio faster than real time, including long stretches of silence. One laptop, one logical CPU per process. The higher latency during scheduling contention still blocks a live claim.

|Probe|Wall time (s)|Peak (MB)|Change after minute 15 (MB)|Worst push (ms)|Unexpected nonspeech words|
|---|---:|---:|---:|---:|---:|
|Read, quiet, noisy and rapid|1746.77|148.28|-2.28|14056.72|0|
|Sparse whisper and music|509.94|151.26|-47.27|1588.27|0|

The first replay detected all 168 expected question openings, and the second detected 40 rapid openings and 10 repetitions of the same whispered word. Maximum measured first-opening deviation was 120 ms. These totals measure word occurrences, not sentence accuracy. The short-file retry recovered the whispered example. Speech mixed with music still had one word error. See acoustic-06.json, release-06.json, constrained-06.jsonl and whisper-stress-06.jsonl.

### Review and playback

61 hand-written identity rules passed constructed pairs with prior-disclosure controls. Both Chrome and Edge suppressed 45 English negatives. These fixtures are known to the developer. No human precision estimate is available. The first multi-suite run timed out on opening the Edge editor and the concurrent playback probe exceeded its 180 s process timeout. The Edge retry passed with the same settings. See incidents-06.md, dialogue-ui.txt, privacy06.txt, rights-live.txt, debian-06.txt and docs/acceptance.md.
