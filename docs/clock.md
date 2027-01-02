# Follow playback on Windows

Use the bundled Windows Sync extension and helper on Windows 10 1809 or newer, x64. No audio file is needed. The Windows edition includes native messaging access at installation. The standalone Companion requests it only when needed. The optional [YouTube session](youtube-session.md) has separate audio permission and local Whisper processing. Ordinary clock following sends no audio. This optional helper reads the Windows media session clock. It cannot read protected audio, alter playback or tell which browser tab owns the session. Use one playing tab with a distinctive title. Only use this feature for media you may follow.

1. Double-click **NoSpoilSetup.exe** and choose **Install**. It installs files for the current Windows account and registers the playback helper for Chrome and Edge. No commands, extension ID or administrator rights are needed. This local build is unsigned.
2. Click **Copy folder path**. In your browser open **Manage extensions**, turn on **Developer mode**, select **Load unpacked** and paste the folder path. Confirm the selection. Use **NoSpoil Companion · Windows Sync**. Disable older unpacked copies if you see two icons.
3. Play a video, open NoSpoil and load an SRT or VTT or choose a permitted subtitle search. Auto-sync starts as soon as the subtitles load. Uncheck **Auto-sync when subtitles load** to disable it across the twelve service families. Only the preference is remembered. The helper checks the cleaned title and tab label against Windows media sessions and matching browser windows locally and sends back timing, speed and playback state. It never sends other session names back.
4. If Windows reports no usable session, Windows Sync checks visible Play, Pause and timeline controls via Windows accessibility. Keep the video tab selected and its window visible. A slider with elapsed and total times or an explicit seconds scale lets the helper correct the clock after seeks. If only the Play or Pause button is visible, **Estimated** counts from connection at 1×. Set **Current player position** and choose **Match position** to align it. Check again after seeking, buffering, ads or speed changes. Missing, ambiguous or localized controls may prevent following. Use the manual clock in that case.
5. Confirm the edition. Turn off service CC manually. Choose **Show captions** and **Float captions**. When the browser reports a pause, speed change or seek, the clock updates automatically. If the service publishes no reliable position, the title changes, the helper disconnects or multiple sessions match, use the manual clock. Windows timing can lag, and ads, buffering or two tabs with similar names can be ambiguous. Check timing again after interruptions.
6. The playback clock follows the timestamps already in the SRT. It cannot repair a different movie cut. Optional audio correction works independently of the helper on all twelve routes and the YouTube embed viewer. Choose **Optional correction for an out-of-time subtitle file** in Companion or **Auto-sync with local audio** in the embed viewer after loading subtitles. Supply an authorized mono or stereo PCM WAV of the same edition from time zero, 16-bit at 8–48 kHz, minimum 20 seconds. The worker samples up to eleven windows and fits a consistent offset and gradual drift. Check the result. Click **Clear audio correction** to reset. Source files remain unchanged. For a short excerpt starting later use **Match captions to audio** in Companion instead. Different cuts, music and overlapping dialogue can make estimates unreliable.

To uninstall, remove the extension from your browser, close the caption window, then reopen NoSpoilSetup.exe and choose **Remove**. Keep the same setup executable for removal. Existing unrelated installations are left alone.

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

The fixture publishes a temporary Windows media timeline with no audible output. The browser checks intercept all service routes and supply controlled playback messages. No login, registry change or access to a subscription video is required. For Windows Sync, first stage the [pinned speech assets](youtube-session.md#build-and-reproduce). For the full round trip run `python tools/sync_bundle.py` and `python tools/clock_setup.py`, then `python tools/clock_roundtrip.py`. This additional test uses disposable browser profiles, temporarily registers the helper for that extension ID, and removes the registration on exit. It refuses to overwrite an installed clock. Real browser sessions can withhold the title or timeline, and Windows identifies the app without identifying the individual tab.

The [YouTube clock](https://developers.google.com/youtube/iframe_api_reference) follows the documented player state, rate and position. The separate Windows path uses [media timeline properties](https://learn.microsoft.com/en-us/uwp/api/windows.media.control.globalsystemmediatransportcontrolssessiontimelineproperties) and the rate reported by the browser. The [shared video discovery approach](https://github.com/9mit/speed-controller/blob/45dfac5f258cb378d868430be87874bf18d2c214/content.js#L604) helped identify the twelve service families. NoSpoil keeps its browser menu activation and reads only matching Windows timing for those services. The local match uses audio energy and cue occupancy. It does not run a speech recognition model.
