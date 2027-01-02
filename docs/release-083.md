## NoSpoil 0.8.3

**For the floating subtitle box, download [NoSpoil-companion-0.8.3.zip](https://github.com/gorantlasadwik/NoSpoil/releases/download/v0.8.3/NoSpoil-companion-0.8.3.zip).** Extract it, open the extensions page in Chrome or Edge, enable Developer mode and choose **Load unpacked**. Select the folder containing manifest.json.

### What changed

* Open a compact caption box, load an SRT or VTT, or opt in to search five public catalogs by tab title. Improved title cleanup covers JioHotstar and hoichoi. Check the edition before displaying captions.
* Use browser actions for YouTube and Shorts, JioHotstar, Netflix, Prime Video, ZEE5, JioCinema, SonyLIV, Airtel Xstream Play, aha, hoichoi, Sun NXT and MX Player. These services use an independent clock. Turn off the service’s CC manually and resync after pauses, ads or seeks. Direct Settings placement on those services remains unverified.
* Compare a permitted WAV excerpt with cue times or measure 40 seconds on an authorized same-origin player. Confirm the suggested offset before applying it. A constant offset cannot correct variable drift.
* Add an owner-controlled subtitle switch with recovery on Alt+O or missed heartbeats. Improve placement on authorized player toolbars, including wrapped controls, vertical layouts and hidden duplicates.
* Improve multilingual review suggestions, including Telugu and mixed dialogue, and suppress repeated identity alerts. Automatic spoiler retiming remains off pending independent validation.

### Other downloads

* **Desktop** includes the Windows x64 editor and CLI. **Extension** is the offline Local editor.
* **Player** includes the owned HTML player, SDK and caption handoff module. **Embed** is the separate Python viewer for permitted YouTube embeds. Run `python NoSpoil-embed-0.8.3.pyz` and open the loopback address it prints.
* **Jobs 0.8.2** is unchanged. The Rust engine remains at 0.8.0. Speech models are separate.
* **Source and evidence** contains the tagged project and test records. Check downloads against **SHA256SUMS.txt**. The packages are unsigned.

### Verification

Chromium and Edge local tests recovered synthetic +1,200 ms and −700 ms offsets, rejected silence and restored the original subtitle after a lost heartbeat. Release packaging verified the application code against the tested snapshot. These are controlled results. Real dialogue accuracy and universal streaming support have not been established.

[Caption box results](https://github.com/gorantlasadwik/NoSpoil/blob/v0.8.3/docs/proofs/caption-box.txt) · [Service matrix](https://github.com/gorantlasadwik/NoSpoil/blob/v0.8.3/docs/streaming-services.md) · [Owner SDK](https://github.com/gorantlasadwik/NoSpoil/blob/v0.8.3/docs/player-owner.md) · [Full changes](https://github.com/gorantlasadwik/NoSpoil/compare/v0.8.2...v0.8.3)
