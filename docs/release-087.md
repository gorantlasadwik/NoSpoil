# NoSpoil 0.8.7 · Regular YouTube playback

**Windows x64** — Download NoSpoilSetup-0.8.7.exe for the helper, Chrome and Edge extension files, and both local speech models. Click Install, copy the folder path and load it once with Developer mode → Load unpacked. The installer is unsigned. Remove any earlier local helper with its matching setup first. Keep this installer for removal.

**Browser only** — NoSpoil-companion-0.8.7.zip can be loaded unpacked without the Windows helper. The bundled local speech models require the Windows installer.

The tested packages retain the extension display label “0.8.7 local”. NoSpoil pauses caption and speech processing during detected ad breaks. It leaves ad controls to YouTube. Telugu mode can separate turns at quiet gaps and check English identity exchanges locally.

Chromium and Edge recovered from extended buffering at 32.55 seconds on a public NASA watch page. A later stall near one minute remains unresolved. Ad transitions passed in controlled tests only. Telugu recognition had 49 word errors across 170 reference words. Review the output before relying on it. Shorts and Netflix are outside this release’s verification scope.

See TEST-RESULTS.txt for measurements and SHA256SUMS.txt for download verification.
