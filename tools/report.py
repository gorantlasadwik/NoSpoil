"""Summarise raw measurements only when all required observations exist."""
from pathlib import Path
import json,statistics
e=Path('evidence')
def read(file):return json.loads((e/file).read_text())
rows=list(map(json.loads,(e/'longrun.jsonl').read_text().splitlines()))
assert [r['audio_minute'] for r in rows]==list(range(1,121))
p=read('playback.json')
loaded=read('playback-loaded.json')
load=read('load-trial.json')
assert len(p['observations'])>=1000
growth=(rows[-1]['rss_bytes']-rows[14]['rss_bytes'])/1e6
peak=max(r['peak_bytes'] for r in rows)/1e6
missing={w:sum(max(0,3-r[w]) for r in rows) for w in ['who','it']}
output=f"""# Local measurement summary · 1 January 2027

Windows 11 x64 build 26300 on one i7-13700H machine. All release thresholds remain targets. See docs/testing.md for commands, exact methods and scope. See STATUS.md for external gates and missing checks.

|Budget|Observation|Scope|
|---|---|---|
|PF01|{', '.join(str(round(t)) for t in p['process_start_to_picker_ms'])} ms|Five headless launches with ordinary OS cache|
|PF02|{read('profile.json')['summary']['total']['p95']/1000:.3f} ms p95|30 in-process warm runs, 5,000 cues with lexical review and reparse|
|PF03|{p['p95_abs_ms']} ms p95, {p['p99_abs_ms']} ms p99, {p['missed']} missed of 1,100, slowest seek {max(p['seek_ms']):.1f} ms|DOM and video frame callback, 10 seeks. No screen scan-out measurement|
|PF04|See per-input measurements below|Synthetic, no qualification|
|PF05|Peak {peak:.2f} MB, RSS change {growth:+.2f} MB|100 ms blocks, 120 one-minute sessions with a single reused recognizer, not an uninterrupted two-hour hypothesis|
|PF06|{read('native.json')['precancel_ms']:.2f} ms|Pre-cancelled batch through exit, no worst-case bound|

## Coverage

The latest run above is one headless sample. The earliest summary in playback-initial.log recorded zero misses. A separate run during sustained CPU work missed nine transitions between media times 93.80 and 94.84 seconds (playback-concurrent.json). Its p95 and p99 were both 40 ms among observed transitions. Frame callbacks and the DOM cannot distinguish skipped output from gaps in observation. The first instrumented run in playback-review.json captured 1,100 transitions and a 1,499.8 ms wall-time gap during the first 40 ms of media. On a later one-thread speech run, {load['audio_s']} s of audio were processed in {load['elapsed_s']} s. The player missed {loaded['missed']} of 1,100, p95 {loaded['p95_abs_ms']} ms, p99 {loaded['p99_abs_ms']} ms and slowest seek {max(loaded['seek_ms']):.1f} ms. See playback-loaded.json and load-trial.json. A separate normal-priority 0.4.0 run missed one cue over a 211 ms callback gap. See playback-loaded-04-normal.json. The latest retry gives background jobs below-normal priority. The previous misses remain unresolved. No physical display qualification.

See jobs-sdk.jsonl for the bounded progress queue trial. That run cancelled a batch in progress and resumed all 100 items. No guarantee for termination during the disk commit.

## Live and offline speech

TinyASR stream processed 7,200 seconds of repeated synthetic English in {rows[-1]['elapsed_s']:.1f} s (RTF {rows[-1]['elapsed_s']/7200:.3f}). Each one-minute region has three questions and three answers. Shortfalls against 360 expected occurrences each were {missing['who']} for “who” and {missing['it']} for “it”. This count can miss a deletion paired with an insertion. The slowest 100 ms push took {max(r['max_push_s'] for r in rows):.3f} seconds. The opt-in real-time playback simulation in live.jsonl observed 1,612 and 6,768 ms delay from first word to committed caption. Live use is unqualified.

|Backend|Fixture|WER|CER|Trigger error ms|Load s|Decode s|RTF|Peak MB|
|---|---|---:|---:|---:|---:|---:|---:|---:|
"""
for backend in ['tiny','cpp','faster']:
    for tag in ['','-adverse']:
        for name,r in read(backend+tag+'.json').items():
            def fmt(key):return '—' if r[key] is None else f'{r[key]:.3f}'
            output+=f"|{backend}|{name}|{fmt('wer')}|{fmt('cer')}|{fmt('onset_error_ms')}|{fmt('load_s')}|{fmt('decode_s')}|{fmt('rtf')}|{r['peak_process_bytes']/1e6:.2f}|\n"
output+="""
A dash indicates no measurable reference or no aligned suffix. Negative error means early display. Word and character error are ratios. A ratio may exceed one due to insertions. See research/model-card.md for pipeline differences. Low-volume speech is not a recorded whisper. Noise is synthetic. No automatic processing is enabled.

## Engineering decision

The stable-ts second pass on the matching English transcript reduced signed error from +60 to +20 ms for both ordinary-volume clips and −2,080 to +20 ms for quiet speech. On synthetic noise, error stayed at −2,100 ms. See second-pass.json. The isolated-region retry and 36 transfer examples are described in research/model-card.md. Script controls in script-comparison.json and script-trials.jsonl exercise 30 prompts. Context offered 12 of 15 scripted reveals and left all 15 known answers unchanged. The pause rule acted on all 30. Both used constructed groups. No human annotations or preference data. Original stays selected by default.

The direct Rust pipeline measured 30.32 ms p95 on the Linux job. Adding a Rust subprocess yielded 39.60 ms and adding the Blood validator yielded 41.68 ms. Keep the direct Rust implementation. A second hardware class is absent. Do not claim a speed advantage from the isolated parser.
"""
scan=read('detection-score.json')
contexts=read('detection-context.json')
speech=list(map(json.loads,(e/'speech-retry.jsonl').read_text().splitlines()))
assert len(speech)==60
offers=lambda swap:sum(r['estimated_us'] is not None for r in speech if r['swapped']==swap)
output+=f"""
## Detection v2 · development controls

These cases test automatic identification followed by a separate simulated editorial approval and real export. Predictions were saved before scoring. The same designed patterns informed the rules. No held-out claim or human judgment.

|Check|Measured|
|---|---|
|Text plus isolated pause|{scan['verified_exports']} exports on {scan['positives']} scripted reveals, {scan['incorrect_ordinary']} ordinary changes out of {scan['ordinary']}|
|Exposure if those proposals were approved|{scan['original_early_ms']} to {scan['estimated_early_ms']} ms, median absolute trigger error {scan['median_absolute_ms']} ms|
|Earlier disclosure challenge, 48 cases|{contexts['2']['false_alerts']} false alerts using two preceding cues, {contexts['8']['false_alerts']} using eight|
|Additional TinyASR sequence and timestamp requirement|{offers(False)} offers on matched files, {offers(True)} on 30 swapped files|

The detector estimates a possible split. A pause can be unrelated to the answer. Speech verification is available only in the optional command. All 30 swapped files include the 15 ordinary controls. See detection-predictions.jsonl, detection-context-first.json, detection-context.json and speech-retry.jsonl.

Class prediction is separate from locating the boundary. On the 30 authored examples, the uncalibrated class heuristic abstained ten times and failed to classify any of the seven comic payoffs correctly. Macro F1 was 0.505. See detection-class.json. All eight early synthetic Telugu and mixed speech recognition retries had word error ratio 1.0. See te-retry.json. These failures block language or genre qualification.

The separate compact classifier diagnostic scored 0.222 macro F1 for line only, 0.722 for one prior turn and 0.630 for prior text without terminal punctuation. The contextual variant classified three of seven comic prompts correctly. A follow-up on 24 unrelated or unsafe replies flagged all 24 as nonordinary. The training set confounds preceding questions with reveals. Reject the learned model. See encoder.json and research/annotation.md.

### Adaptive endpoint trial

|Input|Words emitted|Exact sequence|Longest delay from first recognised word (ms)|Processing factor excluding pacing|
|---|---:|---|---:|---:|
"""
for case in ('new','noise','quiet','silence'):
    record=json.loads((e/f'live-adaptive-{case}.jsonl').read_text().splitlines()[-1])
    assert record['state']=='done'
    output+=f"|{case}|{record['words']}|{record['exact']}|{record['max_latency_ms'] or 'n/a'}|{record['rtf_without_pacing']}|\n"
output+="The 500 ms delay is a minimum buffer after the final word. An endpoint must also be observed. These short playback simulations do not qualify a live product.\n"
before,after=[read('precision-'+tag+'.json')['summary'] for tag in ['baseline','revised']]
draft=read('draft-check.json')['summary']
mix=read('switch-transfer.json')['summary']
base=read('switch-te.json')['summary']
two=read('switch-two-pass.json')['summary']
raw=read('selective.json')['models']['augmented']['summary']
assert before['n']==after['n']==33 and len(read('phrase-tests.json'))==16
assert draft['quiet']['drafts']==0
output+=f"""
## Baseline through 0.5.0

The table below preserves the single-pack baseline. The optional second pack and short-gap retry in dual-short.json yielded 34/248 word errors and 7 exact transcripts on the first 24, then 81/260 errors and 4 exact on the second 24 including 2 refusals. These constructed examples remain unqualified. See pack-languages.txt for 73 model routes and 10 checked language memberships, script-ui.txt for editor controls and companion-grant.txt for five public sources.

|Check|Initial|Revised|
|---|---|---|
|Unrelated responses, 21 new controls|{before['false_alerts']} alerts|{after['false_alerts']} alerts|
|Boundary index on 12 positive controls|{before['correct_word']} correct|{after['correct_word']} correct|
|24 constructed switches, 120 or 800 ms gap|{base['both_scripts']} both scripts, {base['wer']:.2%} WER|{two['both_scripts']} both scripts, {two['wer']:.2%} WER|
|24 extra switches, 0–240 ms gap|{mix['direct_both']} both scripts, {mix['direct_wer']:.2%} WER|{mix['both']} both scripts, {mix['wer']:.2%} WER|

Testing used 71 [OpenSLR 66](https://www.openslr.org/66/) read-speech clips from three distinct speaker identifiers. {draft['native']['drafts']} drafts and {draft['native']['exact']} exact transcripts, WER {draft['native']['wer']:.2%}. Mixed examples use spliced synthetic English. On shorter gaps {mix['refusals']} refusals counted as deletions. A second-script start was within 150 ms of the splice in {mix['within150']} cases. The two original synthetic speech files still produced no usable draft. The 16 phrase tests exercise constructed metadata. They cannot establish semantic equivalence.

Synthetic augmentation left {raw['first24_nonordinary']+raw['next21_nonordinary']} of 45 false predictions in the compact classifier. It remains off. Both Chrome and Edge withheld an already disclosed answer in short-context mode after an eight-cue check. The two-cue CLI experiment measures raw decisions. All estimates require review. See selective.json, detection-ui.txt, draft-check.json, phrase-tests.json, switch-transfer.json and research/model-card.md.
"""
if (e/'release-06.json').exists():
    updated=read('release-06.json')
    output+="""
## 0.6.0 · optional speech review

The two paths use identical clips per row. The first two Telugu sets contributed to development. The third set used different speaker IDs after the spacing rules were fixed. Mixed examples combine native Telugu and synthetic English. Refusals count as deletions.

|Speech set|Clips|Baseline word error|Paired word error|Exact before → after|
|---|---:|---:|---:|---:|
"""
    for name,row in updated['speech'].items():
        old,new=row['before'],row['after']
        output+=f"|{name}|{new['items']}|{old['WER']:.2f}%|{new['WER']:.2f}%|{old['exact']} → {new['exact']}|\n"
    output+="""
Word error and exact sentences can move in opposite directions. The three native groups total 697 words from 133 clips. Overall character error fell from 9.96% to 3.25%. These are read-speech trials. Script checks cannot validate meaning or translated reveal placement. See indic-final.json, indic-mixed.json and research/model-card.md.

### Single-core streaming checks

Each probe processes two hours of audio faster than real time, including long stretches of silence. One laptop, one logical CPU per process. The higher latency during scheduling contention still blocks a live claim.

|Probe|Wall time (s)|Peak (MB)|Change after minute 15 (MB)|Worst push (ms)|Unexpected nonspeech words|
|---|---:|---:|---:|---:|---:|
"""
    for label,row in zip(['Read, quiet, noisy and rapid','Sparse whisper and music'],updated['single_cpu']):
        output+=f"|{label}|{row['wall_seconds']}|{row['peak_MB']}|{row['rss_growth_MB']}|{row['worst_push_ms']}|{row['unmatched_non_speech_words']}|\n"
    output+="""
The first replay detected all 168 expected question openings, and the second detected 40 rapid openings and 10 repetitions of the same whispered word. Maximum measured first-opening deviation was 120 ms. These totals measure word occurrences, not sentence accuracy. The short-file retry recovered the whispered example. Speech mixed with music still had one word error. See acoustic-06.json, release-06.json, constrained-06.jsonl and whisper-stress-06.jsonl.

### Review and playback

61 hand-written identity rules passed constructed pairs with prior-disclosure controls. Both Chrome and Edge suppressed 45 English negatives. These fixtures are known to the developer. No human precision estimate is available. The first multi-suite run timed out on opening the Edge editor and the concurrent playback probe exceeded its 180 s process timeout. The Edge retry passed with the same settings. See incidents-06.md, dialogue-ui.txt, privacy06.txt, rights-live.txt, debian-06.txt and docs/acceptance.md.
"""
(e/'SUMMARY.md').write_text(output,encoding='utf8')
print(output[:1550])
