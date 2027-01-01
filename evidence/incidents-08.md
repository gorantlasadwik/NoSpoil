# 0.8.0 observations and unresolved risks

## Playback

The first [unexplained Edge observation](../docs/edge-observation.txt) lacked synchronized frame and status data. A controlled test now passes three old frame notifications into the installed browser. With 0.7.0 the second stale callback paused and restored Original in [Edge](clock-baseline-msedge-08.jsonl) and [Chrome](clock-baseline-chrome-08.jsonl). The revised [test](../tools/clock_recovery.py) passed with 0.8.0 on both browsers. Five normal splits, including the delayed notifications, completed before a separate pair of current samples with 500 ms clock disagreement correctly restored Original. Explicit reactivation then passed. See [results](clock-08.jsonl). This establishes one cause of that symptom. The initial incident remains unattributed.

Real media callback observations covered 1,100 changes per browser and 10 seeks. [Edge](playback-edge-08.json) and [Chrome](playback-loaded-08.json) each returned 20 ms at p95 and p99. Startup gaps reached 989 and 2,011 ms respectively. Chrome also dropped three frames near 93.6 s. These are DOM observations, with no optical measurement.

## Speech

Both five-minute trials replay the first five minute-long inputs of the older [two-hour Windows trial](continuous-07.jsonl). That earlier run used one thread and affinity to one logical CPU. The [first buffered run](paced-initial-08.jsonl) and [preview-enabled repeat](paced-08.jsonl) used two decoder threads without that affinity limit. Maximum intake delay was 557.28 ms and 15.41 ms respectively, against 3.166 seconds during the first five minutes of the older run. The runs had different loads. This comparison cannot isolate the impact of each change, bound worst-case latency or qualify the new path on constrained hardware. The current repeat still had a 1.38 s decoder call, 13 queued packets and 3.18 s commit delay. The [pipe test](pipe-08.json) measures first output relative to the beginning of its input, including the leading silence. The first harness assumed a 20-second slot. The padded recording did not fit. A 25-second slot retained the whole recording and checked 250 packets. Preview text can be wrong, replaced or withdrawn.

[Mixed-language probes](mixed-08.jsonl) used synthetic English and native Telugu read speech. The two original false mixed drafts involved a transliterated loan with a Telugu suffix and an acronym. Stronger script checks can lose a real one-word switch. Four missing drafts were recovered by re-decoding unassigned margins. One remained unresolved on a short English opening and a Telugu numeric phrase. Preserve the source when the estimated times would overlap. The new 20 combinations reuse voices and phrases. They cannot establish accuracy on natural film dialogue.

## Review and installation

The [additional dialogue controls](../tests/context08.mjs) initially exposed [18 misses and 10 false alarms](context-baseline-08.json). The [retest](context08-08.txt) is a regression measurement after tuning. Roles, ordinary nouns, names and place names can be ambiguous. A name such as May can be missed. No edit or retiming is authorized by these flags.

The first workbench test had no comparison SRT in the new test directory. The original fixture WAV matched the private prior run by SHA-256. Restoring its existing reference draft allowed the [workbench checks](workbench-08.txt) to compare bytes, test refusal, remove packs and resume a batch. The release checker initially iterated accessibility state names as records. It now checks all five state values, including their violations arrays. [Manual contrast items](axe-08.json) remain distinct from automated issues.
