# NoSpoil model card supplement

See the [pack revisions, digests and licensing](model-card.md) for the unchanged dependencies.

## 0.8.0 speech update

No weights changed. The latest [mixed trials](../evidence/mixed-08.jsonl) include every 0.7.0 mixed input, 60 unilingual controls and 20 new splices. Single Latin tokens and short noun phrases with a Telugu suffix no longer suffice as evidence of a switch. The 30-second maximum for reassessing unassigned margins and two-pass time agreement limit speculative decoding. One numeric phrase with an English lead-in remains unresolved. A real single-word switch can also be lost. Only synthetic switches and read speech were measured. No native speaker has qualified these packs for automatic intervention.

The current [preview](../evidence/pipe-08.json) uses the existing English TinyASR pack and VAD with two CPU threads. The CLI receives mono signed 16-bit PCM, reports draft and processing delay, and never writes timing marks. Its latency must be assessed separately from transcription error.
