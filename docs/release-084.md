# NoSpoil 0.8.4 · Regular YouTube playback

**Windows x64** — Download NoSpoilSetup-0.8.4.exe for the helper, Chrome and Edge extension files, and both local speech models. Click Install, copy the folder path and load it once with Developer mode → Load unpacked. The installer is unsigned. Remove any earlier local helper with its matching setup first. Keep this installer for removal.

**Browser only** — NoSpoil-companion-0.8.4.zip can be loaded unpacked without the Windows helper. The bundled local speech models require the Windows installer.

## Changes

- Connect an authorized YouTube watch page and toggle companion captions with NS beside Settings. Opt in separately to transcript import and audio review.
- Select Telugu for the local IndicConformer speech model. Other supported languages use Whisper Tiny. The dialogue rules now recognize more Telugu and mixed English identity answers when a transcript omits a question mark.
- Hold captions during detected ads, seeking and buffering. Wait for the content clock to advance before displaying new lines.

## What was verified

Chromium and Edge passed button placement and clicking, fullscreen containment, 21-row transcript import, audio processing and caption holds on a real NASA watch page. Edge resumed directly after throttling. Chromium remained stuck seeking until the test returned playback to the start. On the second NASA video, Chromium held captions during sustained throttling, but YouTube remained stalled and the recovery check timed out. No live ad appeared. Controlled ad breaks and an original synthesized English reveal passed in both browsers.

All 27 Telugu and mixed-language text checks passed. On six short [OpenSLR 66](https://www.openslr.org/66/) speech samples the new model produced Telugu text on all six. None matched the reference exactly. Mixed-language speech and dialogue from films remain unqualified. Treat warnings as review suggestions. No automatic suppression is guaranteed. Shorts are outside this release's verification scope.

See [test evidence](https://github.com/gorantlasadwik/NoSpoil/blob/v0.8.4/docs/proofs/watch-084.txt), the [YouTube guide](https://github.com/gorantlasadwik/NoSpoil/blob/v0.8.4/docs/youtube-session.md) and [earlier editor downloads](https://github.com/gorantlasadwik/NoSpoil/releases/tag/v0.8.3). SHA256SUMS.txt lists file hashes. No provider endorsement is implied.

[Support NoSpoil](https://github.com/sponsors/gorantlasadwik)
