# NoSpoil model card supplement

See the [pack revisions, digests and licensing](model-card.md) for the unchanged dependencies.

## 0.8.0 speech update

No weights changed. The latest [mixed trials](../evidence/mixed-08.jsonl) include every 0.7.0 mixed input, 60 unilingual controls and 20 new splices. Single Latin tokens and short noun phrases with a Telugu suffix no longer suffice as evidence of a switch. The 30-second maximum for reassessing unassigned margins and two-pass time agreement limit speculative decoding. One numeric phrase with an English lead-in remains unresolved. A real single-word switch can also be lost. Only synthetic switches and read speech were measured. No native speaker has qualified these packs for automatic intervention.

The current [preview](../evidence/pipe-08.json) uses the existing English TinyASR pack and VAD with two CPU threads. The CLI receives mono signed 16-bit PCM, reports draft and processing delay, and never writes timing marks. Its latency must be assessed separately from transcription error.

## 0.8.2 phrase trial

The same pinned TinyASR model, VAD and single-language code run on shorter buffers, using the native offline interface already used by the film worker. There are no training or pack changes. The [read Telugu comparison](../evidence/phrase-te-082.json) uses OpenSLR 66 with the same normalization, labels and error functions as slr66.py. [Stress signals](../evidence/phrase-adverse-082.json) cover a small synthetic test and a whisper recording. A forced boundary may alter punctuation, words and timing. See the [reproduction notes](../docs/testing.md#reproduce-082). No calibration, film language qualification or advance protection.
