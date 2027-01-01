# Model and rule cards · evaluation only

## English v2 detection

Version 0.4.0 ships a deterministic review scanner. The inputs are an unsegmented current dialogue cue, up to two or eight past cues and optionally 20 ms levels. It searches for unresolved question turns, checks action and complement structure, tests prior disclosure and identifies a possible first answer word. It skips protected content, negation, role ambiguity and some earlier clues. Class and identity flags are lexical cues. Unknown is valid. Probabilities are unset. There is no learned encoder, probability calibration or permission to schedule an edit.

Energy alone requires one distinct pause after speech and a readable split across a ±150 ms guard band. It cannot identify speech or the intended speaker. The optional Python helper sends locally recognised English words over a temporary pipe to Rust. It requires an exact normalised sequence and the trigger within 150 ms of the pause. A first word can start up to 150 ms before the cue only within a gap after the preceding cue. Retry isolates the full cue when the initial count differs. A remaining mismatch allows a final pass with up to 150 ms of the preceding gap for decoder warm-up. Original wins on omitted words, substitutions, repeated phrases or conflicting evidence. Extra passes cost more time and may still be wrong. Dismiss or ignore estimates to revert.

The development data include 30 designed audio examples and 48 text controls. A separate swapped-recording check tests abstention. See evidence/detection-score.json, detection-context.json, speech-review.txt and speech-retry.txt. The detector has seen these patterns during development. They support regression tests only. Indirect humour, multiple turns, embedded clues, prior knowledge outside the window and conversational speech require further evaluation.

On 21 additional ordinary answers, the previous release suggested 19. Filtering unsupported question forms, unrelated subjects and descriptive replies reduced that to zero. Exact proposed boundaries changed from 11 to 12 of 12. These are regression cases. The short history browser option also checks eight prior cues for conflicts. Training with additional synthetic nonanswers still left 31 raw false positives in 45 controls and lost five of fifteen paired positives. Keep the learned model disabled. See precision-revised.json and selective.json.

## English v1 baseline

The v1 decision logic is an untrained prior-question and lexical repetition rule. It examines past cues only, with an eight-cue ceiling. It suggests a boundary following a copula, abstains for repeated phrases or missing context and never assigns render authority. It misses paraphrases, earlier clues and unmarked humour. No calibrated probabilities, held-out scores or user preference estimate exist. Roll back by ignoring suggestions and selecting Original.

TinyASR is tested first with TelegramMessenger/TinyASR revision 0b8ad96c026b90e3d47e20fa2b3d7b0c87a68239 and en-ru-uk.tzf.gz. The model card and Rust licence identify Apache 2.0. See packs.log for actual SHA-256 hashes and lengths. Local Python binding [tinyasr 0.3.0](https://pypi.org/project/tinyasr/0.3.0/) identifies GPL-3.0-or-later. It is confined to experiments. Check Silero VAD 6.3 separately before packaging. A binding's assets list is not a guarantee of its compiled source revision.

Compare [ggerganov/whisper.cpp](https://huggingface.co/ggerganov/whisper.cpp) ggml-tiny via pywhispercpp 1.4.1 and [Systran/faster-whisper-tiny](https://huggingface.co/Systran/faster-whisper-tiny) via faster-whisper 1.2.1 with CTranslate2 4.6.2 int8 CPU. Exact revisions, hashes and filenames in compare_assets.py and compare_assets.log. Weight conversion licences and binary linkage remain unqualified. No weights or bindings included in the builds. No fine-tuning, no production backend.

## Telugu

Same Telegram revision, ta-te-kn-ml.tzf.gz. Synthetic speech generated locally with eSpeak NG using Telugu. The Telugu fixture is a question and a family relationship. No fluent pronunciation review. All three engines failed to locate the trigger. TinyASR returned no words. This may reflect synthesiser or VAD mismatch. Do not generalise to Telugu speakers. Keep Original, retain conjuncts and request manual bilingual review.

A separate natural-speaker trial used [OpenSLR 66](https://www.openslr.org/66/), © Google 2018, 2019, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), [He et al., Interspeech 2020](https://doi.org/10.21437/Interspeech.2020-1096). The first complete entries of two partial archives gave 71 Telugu clips from two speakers. The pinned [TinyASR](https://huggingface.co/TelegramMessenger/TinyASR) pack yielded 29 exact normalized transcripts, 32.70% WER and 12.15% CER. This narrow read-speech sample does not establish timing accuracy. No audio, reference text or weights distributed.

## Mixed and translated

Mode mixed uses the Telugu pack. In 24 private splices, resampled Telugu alongside synthetic English, both scripts appeared 13 times in one pass and 24 times with a region retry. Word error fell from 41.13% to 24.19%. Only one transcript was exact. Gaps of 120 or 800 ms and both orders were used. An earlier trial with leading padding refused seven cases. The final retry avoids that padding, uses the pinned runtime's in-memory float32 decoder and converts region times to recording times. Script tags do not identify language or speaker. Names and loan words can mislead this check.

Same Telugu acoustic selection for the original mixed phrase. No backend established code-switching coverage. Synthetic mixed speech does not validate Romanised Telugu. An English rendering with the answer first must stay untouched. No usable parallel phrase model, bilingual gold data or reading profile. A language mismatch blocks approval.

## Reproduction and measurement limits

The English pair uses the same final signal with a 15.100 s inserted onset. Results are in ../evidence/{tiny,cpp,faster}.json. WER uses normalised words and CER uses concatenated code points. A missing suffix has null onset error. Signed error compares first returned matching suffix with the inserted onset. The whisper.cpp trial uses max_len=1 with token timestamps and split_on_word, reporting segment starts as proxies. It is ineligible for automatic timing. Known-word times can be inaccurate even at zero WER. Compare earlier words, not only the final trigger. Full text is deliberately retained only for these synthetic test fixtures.

Loads include import and pack verification on the first sample. Peak memory is a process high-water mark through that row. Audio decoding is included in TinyASR's file path. The two Whisper paths consume predecoded mono 16 kHz float PCM because the installed PyAV 19 rejects the faster-whisper metadata_errors argument. RTFs therefore differ in scope. A fair speed ranking and T08 slow-device signoff remain open. The follow-up stable-ts trial appears below. Low accuracy blocks enabling any pack. No use for identity inference, access replacement or unattended transcription.

## Second-pass results

Follow-up engineering trials in `onsets.py`, `recheck.py` and `transfer.py` compare energy regions and repeat recognition over isolated speech. Rechecking separated the previously early English suffix in four synthetic conditions. On 36 additional generated cases the transfer rule offered 11 of 18 unique examples, with up to 9 ms error among offers, and abstained on all 18 repeated or absent examples. These tests use controlled gaps, known text and local system voices. They provide no reliability estimate for overlapping dialogue, translation or real viewers. See `evidence/transfer.json` in the source bundle.

Stable-ts 2.19.1 (MIT) with the same pinned faster-whisper int8 weights and CPU torch and torchaudio 2.11.0. Only matched, normalised English text was presented for alignment. No translated, silent or failed word cases. Inputs are checked against the PCM hashes from the first pass. The process loaded in 12.52 s, peaked at 438.05 MB and took 0.166–0.315 s per predecoded clip after load. Trigger error changed from +60 to +20 ms on both original English examples, −2,080 to +20 ms on quiet speech and remained −2,100 ms on noise. See ../evidence/second-pass.json and ../docs/testing.md. No production licence review of the optional runtime. This result rejects trusting correct text alone for alignment.

## Review a phrase in a Telugu or mixed draft

Use `python multilingual.py clip.draft.srt plan.json` from the jobs folder. Keep the matching clip.draft.words.json beside the SRT. Copy original_digest from that file into digest in this separate, private plan. Use a complete spoken answer, include honorifics, and enter the matching written phrase in its original order. Include the relevant prior dialogue.

```json
{
  "version": 1,
  "digest": "replace with original_digest",
  "prior": "Nobody recognised the voice.",
  "spoken_phrase": "Mana principal",
  "caption": "Aa anonymous caller evaro telusaa? Mana principal.",
  "written_phrase": "Mana principal",
  "bilingual_mapping_reviewed": false
}
```

This constructed input illustrates phrase grouping. It requires those words in the draft. Different phrases need independent bilingual review before marking the mapping reviewed. The tool cannot establish semantic equivalence. It reports script runs, uses und for undetermined language and retains Latin spelling without inferring English. Word ranges are zero-based and exclude the last index. A listening interval in microseconds locates a possible match. Duplicates, missing words, corrected drafts, a fronted answer and unsupported translations stay unchanged. Neither output approves a split. Verify a correction against the recording because old word times are invalidated.

An additional 24 stress cases combined previously unused Telugu clips with six synthetic English lines and gaps of 0, 60 or 240 ms. Two scripts survived in 20 cases compared with seven in the direct pass. Four refusals count as missing words. WER changed from 54.62% to 39.23%. Three exact strings. The first token in the expected second script fell within 150 ms of the splice in six cases. An earlier English loan word can invalidate this proxy. These are the same speakers and a constructed transition. Natural code-switching and trigger timing remain unqualified.

## 0.5.0 · language routing and speech controls

The [pinned TinyASR file tree](https://huggingface.co/TelegramMessenger/TinyASR/tree/0b8ad96c026b90e3d47e20fa2b3d7b0c87a68239/models) supplies 38 speech files. The catalogue maps 73 distinct codes to file length and SHA-256. The CLI fetch command downloads only the selected model and silero_vad.onnx.gz, saved as vad.gz. Local installers verify the same hashes. No weights are bundled. Only English, Ukrainian, Russian, Telugu, Tamil, Kannada, Malayalam, Hindi, Marathi and Urdu have been checked against loaded model language lists. These checks establish availability only. Review runtime and VAD licences before redistribution.

On 71 Telugu read utterances the current worker generated 71 drafts, 29 exact and 121 word edits out of 370. Alternative playback rates and consensus did not give consistent improvements. No speed change ships. On 24 constructed bilingual items the optional English pass and regional retry gave 34/248 word errors (13.71%) against the earlier 60/248 (24.19%). On another 24 with shorter or absent gaps the result was 81/260 (31.15%) against 102/260 (39.23%). Two abstentions count as full deletions. These are development controls with spliced English. They do not measure conversational code switching or word onset precision. See dual-short.json, te-consensus.json and draft-check.json. Full-film retries operate on regions and have separate tests.

The editor labels scripts without guessing audio language. A narrow identity question and possessive pattern can highlight a Telugu answer. No new timing is inferred or applied. Nine scripted cases per browser establish positive and negative behavior only. Prior disclosure outside eight cues and ambiguous transliterations can still give false positives.
