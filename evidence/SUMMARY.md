# Local measurement summary · 1 January 2027

Windows 11 x64 build 26300 on one i7-13700H machine. All release thresholds remain targets. See docs/testing.md for commands, exact methods and scope. See STATUS.md for external gates and missing checks.

|Budget|Observation|Scope|
|---|---|---|
|PF01|900, 855, 830, 852, 848 ms|Five headless launches with ordinary OS cache|
|PF02|25.684 ms p95|30 in-process warm runs, 5,000 cues with lexical review and reparse|
|PF03|20 ms p95, 20 ms p99, 0 missed of 1,100, slowest seek 64.5 ms|DOM and video frame callback, 10 seeks. No screen scan-out measurement|
|PF04|See per-input measurements below|Synthetic, no qualification|
|PF05|Peak 144.62 MB, RSS change -18.29 MB|100 ms blocks, 120 one-minute sessions with a single reused recognizer, not an uninterrupted two-hour hypothesis|
|PF06|12.00 ms|Pre-cancelled batch through exit, no worst-case bound|

## Coverage

The latest run above is one headless sample. The earliest summary in playback-initial.log recorded zero misses. A separate run during sustained CPU work missed nine transitions between media times 93.80 and 94.84 seconds (playback-concurrent.json). Its p95 and p99 were both 40 ms among observed transitions. Frame callbacks and the DOM cannot distinguish skipped output from gaps in observation. The first instrumented run in playback-review.json captured 1,100 transitions and a 1,499.8 ms wall-time gap during the first 40 ms of media. On a later one-thread speech run, 780 s of audio were processed in 122.81606099987403 s. The player missed 0 of 1,100, p95 20 ms, p99 20 ms and slowest seek 42.7 ms. See playback-loaded.json and load-trial.json. The earlier nine misses remain unexplained. No physical display qualification.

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
