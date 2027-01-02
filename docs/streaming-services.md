# Streaming services in NoSpoil Companion

**2 January 2027 · Development branch** · [How to use Companion](companion-local.md) · [Provider decisions](../research/companion-platforms-local.md) · [GitHub source review](../research/extension-audit.md)

Activate the extension on a movie tab. Choose the subtitle language, then **Open mini player & find** or **Search by tab title**. If the service replaces the browser’s right-click menu, use the toolbar icon or an assigned keyboard shortcut. Reopen the action on the destination tab after a redirect or loss of temporary access.

These twelve services use independent controls. [Windows Sync](clock.md) can follow a matching Windows media session. If none is usable it looks for visible playback controls in the matching browser window through Windows accessibility. A displayed **Estimated** clock follows Play and Pause at 1×. It starts counting when connected and cannot detect a seek. Choose **Match position** to correct it. Keep the video tab selected. The helper never changes player controls or captions. Verify the edition, then set the independent time or match a unique line locally. Recheck after seeking or ads. A matching subtitle may be unavailable. The [owner player](player-owner.md) has a separate native button alongside Settings.

![Independent caption window in Edge with a synthetic SonyLIV tab and test subtitle](proofs/edge-mini-www.sonyliv.com.png)

## Compact caption box

Click the extension icon to open a 470 × 488 window. On a recognized service use **Open SRT / VTT** for a local file or **Open mini player & find** for an opt-in search. Verify the edition, turn off the service’s CC and choose **Float captions**. Move the window into position. Set the current player time and start the independent clock with playback. Match a line again after ads, seeks or pauses. Some browsers limit floating windows in fullscreen.

**Sync audio** compares a local 20–120 second 16-bit PCM WAV excerpt with the loaded cue intervals. Enter the excerpt’s start in movie seconds. On an authorized ordinary player, **Compare player audio** measures 40 seconds of audio levels from the same-origin video at normal speed. Audio stays in memory. NoSpoil does not capture a protected stream, microphone or tab. Only use audio you have permission to process.

The estimate is a single offset in 100 ms steps inside ±6 seconds. A positive delay shows the track later. Quiet input, repeated rhythms, music or a different cut can make this unreliable. Check the match before applying. This changes the viewer offset only. It cannot identify words or fix drift. For supported owner pages see [the caption switch](player-owner.md#optional-subtitle-switch-for-companion).

[Local audio and recovery results](proofs/caption-box.txt) · [Earlier button geometry run](proofs/extra-control-rows.txt)

![Compact caption controls on an intercepted local test page in Chromium](proofs/chromium-caption-box.png)

## Earlier browser coverage

Chromium 156 and Edge 159 both passed [activation on public pages](proofs/extended.txt) for all twelve services. The test used temporary signed-out profiles and loaded only the main public document. The service did not receive extension scripts. A separate [title test](proofs/titles.txt) kept the detected text local. Rows below describe that second test. A help page or service label cannot verify playback.

| Service | Domains and paths | Observed public title result in both browsers |
| --- | --- | --- |
| YouTube and Shorts | youtube.com/watch, /shorts, youtu.be, youtube-nocookie.com | Tears of Steel. A [separate live lookup](proofs/open-film.txt) fetched and scanned 81 cues. Shorts and short links were tested on fixtures. |
| Disney+ Hotstar / JioHotstar | hotstar.com, jiohotstar.com | baaghi 2 from a public movie address when the label contained only promotional text |
| Netflix | netflix.com | RRR |
| Prime Video | primevideo.com and the regional Amazon video paths below | Kalki 2898 AD |
| ZEE5 | zee5.com | Movie page returned 403. The public help page passed activation. |
| JioCinema | jiocinema.com | Homepage slogan rejected. A redirect may change the active service. |
| SonyLIV | sonyliv.com | Puzhu |
| Airtel Xstream Play | airtelxstream.in, xstreamplay.in | Parivarik ManuRanjan 2026 |
| aha | aha.video | Colour Photo 2020 |
| hoichoi | hoichoi.tv | About page returned 403. The public help center passed activation. |
| Sun NXT | sunnxt.com | Nilakanta |
| MX Player | mxplayer.in | About page rejected |

The [routing table](../web/companion/platforms.js) includes Amazon paths beginning with `/gp/video/`, `/gp/product/video/` or `/Prime-Video/` on 23 suffixes. They are com, in, co.uk, de, co.jp, com.au, ca, fr, it, es, com.br, com.mx, nl, se, pl, com.be, ie, sg, ae, sa, com.tr, eg and co.za. The [routing tests](../tests/platforms.mjs) cover these patterns and exclude store pages. Availability varies by region.

## What was tested

* [Browser context menus](proofs/menus.txt) and [mini windows](proofs/mini.txt) each passed 36 checks across 18 intercepted routes in two browsers. Each menu was invoked through Windows UI Automation. The latest Edge run needed one retry on the JioHotstar browser menu. The [fixtures](../tools/platform_cases.py) supply fictional tabs and catalog responses, with no service accounts or streams.
* [Independent title lookup](proofs/hosts.txt) and [attachment refusals](proofs/rights.txt) cover every route. The extension opens without sharing a title. Search sends a cleaned title and language to subtitle catalogs after activation and consent. A strict JioHotstar movie path can supply the name alone. The extension omits the address, movie ID and tracking parameters. A change of tab title or URL clears the selection.
* [Player replacement tests](proofs/dock-live.txt) cover 22 Settings labels, in-place gear changes, ambiguous buttons, toolbar redraws, owner slots and removal on authorized players. No provider-owned toolbar placement has been certified.
* The [YouTube open film test](proofs/open-film.txt) uses an actual public watch-page title and real catalogs. No movie name was typed. After fetching the track, the extension scanned it locally and left display off. It did not check timing against the video. The [official embedded player](youtube-local.md) provides a separate clock outside the service watch page.

## Actual button placement on authorized players

The green subtitle icon in the two images below is the NoSpoil control inserted by Companion. The original Settings buttons remain clickable. These are locally served player distributions playing an owned test video. Neither image represents an approved provider integration.

![NoSpoil directly before the ArtPlayer Settings button in Chromium](proofs/chromium-artplayer.png)
![NoSpoil directly before the DPlayer Settings button in Edge](proofs/edge-dplayer.png)

| Surface | Observed position and behavior |
| --- | --- |
| ArtPlayer 5.4.0 and DPlayer 1.27.1 | The NoSpoil and Settings button boxes touched with aligned centers in normal and fullscreen playback. Both original Settings menus opened and closed in Chromium and Edge. [Geometry and menu checks](proofs/libraries.txt) |
| Plyr 3.8.5, Vidstack 1.15.7 and Media Chrome 4.19.5 | Beside Settings or its trigger wrapper. Tests exercised the original Plyr and Vidstack menus. [Player results](proofs/hosts.txt) |
| Shaka Player 5.4.0, Video.js 8.24.2 and xgplayer 3.0.28 | The test configurations expose an overflow, picture-in-picture or fullscreen button. These placements count separately from Settings. |
| Custom owner toolbars | A three-pixel gap across top, bottom, side and right-to-left rows in two browsers. Each row was rebuilt with a bare trigger, menu wrapper and tooltip wrapper. [Geometry, keyboard and caption restoration](proofs/layouts.txt) |

![Vertical toolbar on an authorized test player in Edge](proofs/edge-rail-side.png)

An owner can link an upper or side toolbar to its video with a unique video ID and an exact matching aria-controls value. The toolbar must be inside the same player and accessible document or open component. The example below identifies the controls for a video. It does not grant permission or change the service rules.

<pre>&lt;video id="feature" src="film.mp4"&gt;&lt;/video&gt;
&lt;nav role="toolbar" aria-controls="feature" aria-orientation="vertical"&gt;
  &lt;button type="button" aria-label="Settings"&gt;⚙&lt;/button&gt;
&lt;/nav&gt;</pre>

[Repeated layout checks](proofs/layouts-confirm.txt) and [repeated library and catalog checks](proofs/hosts-confirm.txt) passed with the same package digest. See the [earlier failed assertions](proofs/toolbar-incidents.txt) for what was retried.

## Repeat the checks

Use the [local build instructions](../STATUS.md). Run these from the repository root with the Windows browser test dependencies available. Keep the headed menu test in the foreground. Only the public route checks below need service network access. The open film test also contacts the public catalogs.

```powershell
node tests/platforms.mjs
python tools/toolbar_players_test.py --menus
python tools/toolbar_players_test.py --mini
python tools/toolbar_players_test.py --layouts
python tools/toolbar_players_test.py --libraries
python tools/rights_test.py --local
python tools/public_routes.py --extended
python tools/public_routes.py --titles
python tools/public_routes.py --open-film
```
