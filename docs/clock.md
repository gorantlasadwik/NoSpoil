# Follow playback on Windows

Use the bundled Windows Sync extension and helper on Windows 10 1809 or newer, x64. No audio file is needed. The Windows edition includes native messaging access at installation. The standalone Companion requests it only when needed. This optional helper reads the Windows media session clock. It cannot read protected audio, alter playback or tell which browser tab owns the session. Use one playing tab with a distinctive title. Only use this feature for media you may follow.

1. Extract NoSpoil-sync-local.zip to a permanent folder. It contains the companion and clock folders and a separate YouTube viewer. For the viewer, run `python NoSpoil-embed-local.pyz` and open the printed local address. No helper is needed for the viewer. Load the Companion directory in Chrome or Edge through Extensions → Developer mode → Load unpacked.
2. Open a video tab and activate NoSpoil. Expand **Windows setup**. In Command Prompt in the helper folder, run the displayed command with your own extension ID. This registers a native messaging host only for your Windows account and that ID. Repeat once for each browser you use. No administrator access, background service or network port is needed.
3. Start the movie. Load the matching SRT or VTT, or opt in to a title search. Enable **Auto-sync when subtitles load** once. This stores only an on/off preference, shared by all 12 service routes. Each time a subtitle file loads in Companion, the clock will connect automatically. Choose **Follow playback** for just this session. The extension sends the service label, browser title and cleaned title to the local helper. It checks browser sessions and returns timing, speed and playback state. It never sends other session names back. Disconnect or close Companion to stop.
4. Confirm the edition. Turn off service CC manually. Choose **Show captions** and **Float captions**. When the browser reports a pause, speed change or seek, the clock updates automatically. If the service publishes no reliable position, the title changes, the helper disconnects or multiple sessions match, use the manual clock. Windows timing can lag, and ads, buffering or two tabs with similar names can be ambiguous. Check timing again after interruptions.
5. The playback clock follows the timestamps already in the SRT. It cannot repair a different movie cut. Optional audio correction works independently of the helper on all twelve routes and the YouTube embed viewer. Choose **Optional correction for an out-of-time subtitle file** in Companion or **Auto-sync with local audio** in the embed viewer after loading subtitles. Supply an authorized mono or stereo PCM WAV of the same edition from time zero, 16-bit at 8–48 kHz, minimum 20 seconds. The worker samples up to eleven windows and fits a consistent offset and gradual drift. Check the result. Click **Clear audio correction** to reset. Source files remain unchanged. For a short excerpt starting later use **Match captions to audio** in Companion instead. Different cuts, music and overlapping dialogue can make estimates unreliable.

To unregister, close Companion and repeat the setup command replacing install with remove. Do that before moving the helper or changing extension ID. Remove the extracted files afterwards. Uninstall the Windows Sync extension when finished.

Developers can build with Python 3.13, Windows SDK metadata and the x64 .NET Framework compiler using `python tools/clock_build.py`. Running `NoSpoilClock.exe diagnose` checks Windows availability without reporting session details. The executable is unsigned.

## Offline verification

Use the pinned 0.8.1 base ZIPs listed in the build guide. Run the following from the Git checkout with the local Playwright environment and owned fixtures available.

```
python tools/companion_local.py
python tools/embed_local.py
python tools/clock_build.py --fixture
build\NoSpoilClock.exe diagnose
build\ClockFixture.exe
python tools/embed_test.py
python tools/toolbar_players_test.py --clocks
python tools/toolbar_players_test.py --box
```

The fixture publishes a temporary Windows media timeline with no audible output. The browser checks intercept all service routes and supply controlled playback messages. No login, registry change or access to a subscription video is required. For the full round trip run `python tools/sync_bundle.py` then `python tools/clock_roundtrip.py`. This additional test uses disposable browser profiles, temporarily registers the helper for that extension ID, and removes the registration on exit. It refuses to overwrite an installed clock. Real browser sessions can withhold the title or timeline, and Windows identifies the app without identifying the individual tab.

The [YouTube clock](https://developers.google.com/youtube/iframe_api_reference) follows the documented player state, rate and position. The separate Windows path uses [media timeline properties](https://learn.microsoft.com/en-us/uwp/api/windows.media.control.globalsystemmediatransportcontrolssessiontimelineproperties) and the rate reported by the browser. The [shared video discovery approach](https://github.com/9mit/speed-controller/blob/45dfac5f258cb378d868430be87874bf18d2c214/content.js#L604) helped identify the twelve service families. NoSpoil keeps its browser menu activation and reads only matching Windows timing for those services. The local match uses audio energy and cue occupancy. It does not run a speech recognition model.
