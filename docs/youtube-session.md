# YouTube watch pages and Shorts

Use the current local Companion extension or the [Windows installer](clock.md). This feature is separate from the [embed viewer](youtube-local.md). It is off by default. No added extension permissions are required.

## Connect a video you are authorized to use

1. Open NoSpoil from the toolbar on the video tab. Choose the caption language. Expand **Connect this YouTube video or Short**. Only confirm if you have permission for the button, timing and caption access. Audio analysis has a second, independent checkbox.
2. Select **Connect this video**. On a supported watch player, NS appears immediately before Settings. A Short can expose Settings or a separate action row. If neither anchor is present, use the companion. Controls are added only for this connection. Reopening a different Short requires a fresh connection.
3. The companion checks enabled subtitle and caption tracks. With an accessible track, review the imported cues and use NS to toggle the companion display. When only rendered CC is available, turn on CC to review displayed lines as they appear. NS toggles the live copy. Without text, use an authorized SRT or VTT. A local track already loaded takes priority. YouTube CC remains visible when enabled, so it can reveal a line first.
4. Optional audio analysis uses the active video stream locally. The helper checks energy near flagged captions. An installed on-device speech language pack and browser support for track input are needed for spoken-text review. Without them, **Audio levels only** is a timing hint. Silence is insufficient to identify words. Estimates and review flags never rewrite the track or automatically conceal dialogue. No cloud recognition or microphone fallback is provided. Encrypted and unreadable audio are unavailable.
5. NoSpoil holds the display on recognized ads, buffering, stalled time, seeks or suspect duration changes. It samples the video clock again after stable playback. Undetected ads and changed player layouts can still cause mismatches. **Stop & clear** disconnects, clears the track and removes the button. Closing the companion also ends the connection.

## Boundaries and verification

The independent mode still follows the Windows clock on signed-out pages. It cannot identify every ad or buffering event. The optional adapter operates in the extension isolated world on the selected watch page or Short. It does not download private caption URLs, use account credentials, modify the player's settings or interact with embedded YouTube frames. A full track requires exposed, readable timed cues. Visible text cannot recover captions that have not been displayed. Official [caption downloads](https://developers.google.com/youtube/data/reference/rest/v3/captions/download) require edit permission and are not used here.

The [SponsorBlock player code](https://github.com/ajayyy/SponsorBlock/blob/master/src/content.ts) illustrates the impact of player layout changes. [Subtitle Sync](https://github.com/parryd/subtitle-sync-for-netflix/blob/main/content.js) follows media time. NoSpoil independently implements per-video authorization, scoped control discovery and teardown. Browser references include [speech track input](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition/start) and [on-device recognition](https://developer.mozilla.org/en-US/docs/Web/API/SpeechRecognition/processLocally).

[Evidence](proofs/youtube-session.txt) separates local authorized player checks from real signed-out playback checks. The former use owned intercepted pages and synthetic audio. The latter use generated markers with the independent clock. Neither demonstrates recognition accuracy, real ad coverage, or provider authorization for the adapter.
