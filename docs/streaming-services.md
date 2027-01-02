# Streaming services in NoSpoil Companion

**2 January 2027 · Development branch** · [How to use Companion](companion-local.md) · [Provider decisions](../research/companion-platforms-local.md) · [GitHub source review](../research/extension-audit.md)

Activate the extension on a movie tab. Choose the subtitle language, then **Open mini player & find** or **Search by tab title**. If the service replaces the browser’s right-click menu, use the toolbar icon or an assigned keyboard shortcut. Reopen the action on the destination tab after a redirect or loss of temporary access.

These twelve services use independent controls. NoSpoil does not read their playback clock, change their controls or replace their captions. Verify the edition, then set the independent time or match a unique line locally. Recheck after seeking or ads. A matching subtitle may be unavailable. The [owner player](player-owner.md) has a separate native button alongside Settings.

![Independent caption window in Edge with a synthetic SonyLIV tab and test subtitle](proofs/edge-mini-www.sonyliv.com.png)

## Browser coverage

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

* [Browser context menus](proofs/menus.txt) and [mini windows](proofs/mini.txt) each passed 36 checks across 18 intercepted routes in two browsers. Each menu was invoked through Windows UI Automation. The Edge Netflix menu needed one retry. The [fixtures](../tools/platform_cases.py) supply fictional tabs and catalog responses, with no service accounts or streams.
* [Independent title lookup](proofs/hosts.txt) and [attachment refusals](proofs/rights.txt) cover every route. The extension opens without sharing a title. Search sends a cleaned title and language to subtitle catalogs after activation and consent. A strict JioHotstar movie path can supply the name alone. The extension omits the address, movie ID and tracking parameters. A change of tab title or URL clears the selection.
* [Player replacement tests](proofs/dock-live.txt) cover 22 Settings labels, in-place gear changes, ambiguous buttons, toolbar redraws, owner slots and removal on authorized players. No provider-owned toolbar placement has been certified.
* The [YouTube open film test](proofs/open-film.txt) uses an actual public watch-page title and real catalogs. No movie name was typed. After fetching the track, the extension scanned it locally and left display off. It did not check timing against the video. The [official embedded player](youtube-local.md) provides a separate clock outside the service watch page.

## Repeat the checks

Use the [local build instructions](../STATUS.md). Run these from the repository root with the Windows browser test dependencies available. Keep the headed menu test in the foreground. Only the public route checks below need service network access. The open film test also contacts the public catalogs.

```powershell
node tests/platforms.mjs
python tools/toolbar_players_test.py --menus
python tools/toolbar_players_test.py --mini
python tools/rights_test.py --local
python tools/public_routes.py --extended
python tools/public_routes.py --titles
python tools/public_routes.py --open-film
```
