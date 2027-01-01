# NoSpoil for authorized YouTube embeds

The local companion uses the [YouTube IFrame Player API](https://developers.google.com/youtube/iframe_api_reference). It shows your subtitles and all NoSpoil controls below an ordinary, embeddable video. YouTube retains its own controls. This viewer runs separately from the browser extension. It never modifies a watch page.

## Run locally

Use Python 3.13 on Windows, as tested. No pip install, API key or administrator access is needed to run the packaged viewer. Start it from its folder in PowerShell.

```powershell
python .\NoSpoil-embed-local.pyz
```

1. Open the printed loopback URL in Chrome or Edge. Keep the terminal open.
2. Enter an authorized YouTube link or 11-character ID. Selecting **Open player** connects to YouTube, which receives ordinary embed traffic and applies its own terms, cookies and player settings. Playback availability depends on the video, account, network and region.
3. Choose a UTF-8 SRT or WebVTT file up to 8 MiB for the same edition. Press **Show captions**, then play the video. Use the half-second controls for a constant offset. A positive value displays captions later.
4. **Review suggestions** asks for confirmation before showing future lines. Use **Next suggestion** and **Close review** or Escape. Automatic checking can miss a reveal or mark an ordinary line. It never changes the file or its timing.
5. **Stop & clear** removes the player and the track. Close the tab and press Ctrl+C in the terminal when finished.

Use the desktop editor for authorized timing edits before playback. The browser's own captions can reveal text first. Native fullscreen can exclude the outside panel. This route cannot establish ad state, match different cuts, force availability or provide reliable synchronization on live streams. Do not rely on it to suppress an original caption.

## Data and permissions

The launcher serves a fixed set of bundled files from two local ports on 127.0.0.1. The local caption page has its own origin. It runs the packaged WebAssembly parser and local language checks. A different origin hosts the official player API. The bridge sends playback state, media identity, duration and position to the viewer. The viewer checks the source window, origin and selected video, and clears stale output. The caption text, filename and scan results are never passed to the player bridge. No background search, accounts, permanent host access, content capture, telemetry or signing are involved. Anyone using the device can see captions displayed on screen.

[YouTube's embedded player rules](https://developers.google.com/youtube/terms/required-minimum-functionality#embedded-youtube-player-and-player-playback) restrict covering player controls. NoSpoil keeps its entire panel outside the frame. [Verification and limitations](../research/toolbar-local.md) include live tests and an isolated clock test.
