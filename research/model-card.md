# Model and rule cards · evaluation only

## English

The v1 decision logic is an untrained prior-question and lexical repetition rule. It examines past cues only, with an eight-cue ceiling. It suggests a boundary following a copula, abstains for repeated phrases or missing context and never assigns render authority. It misses paraphrases, earlier clues and unmarked humour. No calibrated probabilities, held-out scores or user preference estimate exist. Roll back by ignoring suggestions and selecting Original.

TinyASR is tested first with TelegramMessenger/TinyASR revision 0b8ad96c026b90e3d47e20fa2b3d7b0c87a68239 and en-ru-uk.tzf.gz. The model card and Rust licence identify Apache 2.0. See packs.log for actual SHA-256 hashes and lengths. Local Python binding [tinyasr 0.3.0](https://pypi.org/project/tinyasr/0.3.0/) identifies GPL-3.0-or-later. It is confined to experiments. Check Silero VAD 6.3 separately before packaging. A binding's assets list is not a guarantee of its compiled source revision.

Compare [ggerganov/whisper.cpp](https://huggingface.co/ggerganov/whisper.cpp) ggml-tiny via pywhispercpp 1.4.1 and [Systran/faster-whisper-tiny](https://huggingface.co/Systran/faster-whisper-tiny) via faster-whisper 1.2.1 with CTranslate2 4.6.2 int8 CPU. Exact revisions, hashes and filenames in compare_assets.py and compare_assets.log. Weight conversion licences and binary linkage remain unqualified. No weights or bindings included in the builds. No fine-tuning, no production backend.

## Telugu

Same Telegram revision, ta-te-kn-ml.tzf.gz. Synthetic speech generated locally with eSpeak NG using Telugu. The Telugu fixture is a question and a family relationship. No fluent pronunciation review. All three engines failed to locate the trigger. TinyASR returned no words. This may reflect synthesiser or VAD mismatch. Do not generalise to Telugu speakers. Keep Original, retain conjuncts and request manual bilingual review.

## Mixed and translated

Same Telugu acoustic selection for the mixed phrase. No backend established code-switching coverage. Synthetic mixed speech does not validate Romanised Telugu. An English rendering with the answer first must stay untouched. No usable parallel phrase model, bilingual gold data or reading profile. A language mismatch blocks approval.

## Reproduction and measurement limits

The English pair uses the same final signal with a 15.100 s inserted onset. Results are in ../evidence/{tiny,cpp,faster}.json. WER uses normalised words and CER uses concatenated code points. A missing suffix has null onset error. Signed error compares first returned matching suffix with the inserted onset. The whisper.cpp trial uses max_len=1 with token timestamps and split_on_word, reporting segment starts as proxies. It is ineligible for automatic timing. Known-word times can be inaccurate even at zero WER. Compare earlier words, not only the final trigger. Full text is deliberately retained only for these synthetic test fixtures.

Loads include import and pack verification on the first sample. Peak memory is a process high-water mark through that row. Audio decoding is included in TinyASR's file path. The two Whisper paths consume predecoded mono 16 kHz float PCM because the installed PyAV 19 rejects the faster-whisper metadata_errors argument. RTFs therefore differ in scope. A fair speed ranking and T08 slow-device signoff remain open. The follow-up stable-ts trial appears below. Low accuracy blocks enabling any pack. No use for identity inference, access replacement or unattended transcription.

## Second-pass results

Follow-up engineering trials in `onsets.py`, `recheck.py` and `transfer.py` compare energy regions and repeat recognition over isolated speech. Rechecking separated the previously early English suffix in four synthetic conditions. On 36 additional generated cases the transfer rule offered 11 of 18 unique examples, with up to 9 ms error among offers, and abstained on all 18 repeated or absent examples. These tests use controlled gaps, known text and local system voices. They provide no reliability estimate for overlapping dialogue, translation or real viewers. See `evidence/transfer.json` in the source bundle.

Stable-ts 2.19.1 (MIT) with the same pinned faster-whisper int8 weights and CPU torch and torchaudio 2.11.0. Only matched, normalised English text was presented for alignment. No translated, silent or failed word cases. Inputs are checked against the PCM hashes from the first pass. The process loaded in 12.52 s, peaked at 438.05 MB and took 0.166–0.315 s per predecoded clip after load. Trigger error changed from +60 to +20 ms on both original English examples, −2,080 to +20 ms on quiet speech and remained −2,100 ms on noise. See ../evidence/second-pass.json and ../docs/testing.md. No production licence review of the optional runtime. This result rejects trusting correct text alone for alignment.
