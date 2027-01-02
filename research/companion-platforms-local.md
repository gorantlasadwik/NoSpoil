# Local Companion · platform research and permissions · 1 January 2027

This is a work queue for desktop web browsers. Audience measures differ by country and metric. The [IBEF India industry summary](https://www.ibef.org/news/india-s-ott-market-expands-to-1-45-billion-monthly-active-users-driven-by-data-smartphones) identifies YouTube, JioHotstar, Netflix and Prime Video among the most-used services. [Nielsen’s US TV viewing report](https://www.nielsen.com/news-center/2026/tv-viewing-hits-12-month-high-in-nielsens-january-report-of-the-gauge/) also highlights platforms including Peacock, Tubi and The Roku Channel. These sources help prioritize testing. They do not measure the same audiences or establish integration rights.

## What the controls do

All [twelve requested services](../docs/streaming-services.md) have browser-owned menu entries and floating controls. [Local menu evidence](toolbar-local.md) records the tests, limitations and new contextMenus permission. No player grants changed.

* **Authorized player** uses activeTab and scripting permissions only after a user activates the extension and confirms access. The optional NoSpoil button goes before a single matching Settings button within the lower portion of the video. It falls back to a compact control on a trusted ordinary player when no suitable Settings control exists. Original player controls and track visibility remain unchanged. The displayed caption text is available to that page. Closed roots, cross-origin frames, inaccessible media and browser-owned full-screen surfaces can prevent placement.
* **Browser title** uses [temporary activeTab access](https://developer.chrome.com/docs/extensions/develop/concepts/activeTab) after a user action. No provider network call, player access or website modification is required. The title can be generic or wrong. A user opts into sharing the cleaned title and language with public subtitle catalogs. A change of title or tab invalidates the old selection. An external subtitle needs an edition and rights check.
* **Float controls** opens an independent window on supported browsers. It provides playback for the independent clock, caption visibility and ±0.5-second adjustment. A unique line you just heard can set the independent clock locally. No line is shared with the site or catalog. It does not control a restricted player. There is no hidden site clock in title-only mode.

## Signed-out verification and separate embedded playback

The [additional checks](toolbar-local.md) include real public pages for all six service labels in Chromium and Edge. They exercise activation and denial of direct attachment. The earlier intercepted routes remain separate tests. ZEE5's terms page returned 403 in the trial, so an official help article was used as an additional public surface. No real service-owned control bar was modified.

The [standalone embed viewer](../docs/youtube-local.md) uses the [official YouTube player reference](https://developers.google.com/youtube/iframe_api_reference). Chrome and Edge followed the official public sample with a local SRT, outside the frame. This is a distinct route from the extension's title-only action on a watch page. The provider documents below were checked for the designated interfaces. No approval for direct button insertion has been documented.

## Platform decisions

Rechecked the linked platform documents on 1 January 2027. No documented partner approval for this product was found in the repository. The PRD section 21 permission gate still applies. On ordinary authorized players, the settings marker and open component support do not change any provider restrictions.

| Platform | Evidence | Current path and missing requirement |
|---|---|---|
| YouTube watch page and embeds | [Watch-page terms](https://www.youtube.com/static?template=terms) and [embedded player requirements](https://developers.google.com/youtube/terms/required-minimum-functionality#embedded-youtube-player-and-player-playback) cover different surfaces. | No changes to the watch page or layers over embedded controls. Independent title and clock only. For an authorized embed use documented APIs and captions outside the player. |
| Netflix | [Terms](https://help.netflix.com/legal/termsofuse) address inserted code, data extraction and manipulation. | No player injection, stream inspection or scraping. Browser label only where permitted. Express authorization and a tested interface are outstanding. |
| JioHotstar India | [India terms](https://secure-media.hotstar.com/web-assets/prod/terms-production_IN.html) restrict modifying and capturing platform content. | Independent clock. No site scripts, caption capture or verified ad transition. Need regional and player approval. |
| Prime Video / Amazon | [Terms](https://www.primevideo.com/help?nodeId=202095490&view-type=content-only) cover protected digital content and DRM. | No authorized caption or clock API established. The PRD keeps access off pending one. Independent route only. |
| aha | [Terms](https://www.aha.video/tc.html) address modifying the platform. | Title route only. No approved native integration. |
| ZEE5 | [Terms](https://www.zee5.com/termsofuse) restrict modification and capture. | Title route only. No approved native integration. |
| JioCinema | [Public site](https://www.jiocinema.com/) | Separate label. Reject the generic sports and movies slogan. Follow the destination service after a redirect. |
| SonyLIV | [Movie page](https://www.sonyliv.com/movies/puzhu-hindi-1000170985) | Remove the playback invitation and language tag. |
| Airtel Xstream Play | [Movie page](https://www.airtelxstream.in/movies/parivarik-manuranjan/SONYLIV_VOD_MOVIE_1090553606) | Check repeated title agreement and retain an explicit release year. Both domains share a label. |
| hoichoi | [About page](https://hoichoi.tv/about-us) | Independent controls. No live player or catalog verification. |
| Sun NXT | [Movie page](https://www.sunnxt.com/telugu-movie-nilakanta-2026/detail/243545) | Handle the service's full movie and language suffixes. |
| MX Player | [About page](https://www.mxplayer.in/about) | Recognize Amazon MX Player branding. Withhold the About label. |

The additional six entries were reviewed on 2 January 2027. The links identify public test surfaces. No partner API or permission to alter these players has been established.

The NoSpoil extension has no standing access to these sites. Intercepted-domain tests used fictional pages with temporary test grants. Real accounts, subscription playback and service player controls were not tested. A logo or visible button from a different extension does not establish an integration agreement.

## Broader catalog of browser labels

The current parser has **45 label strings**, including aliases. The fixture suite checks removal of branding and refusal to search for a service name alone. Aliases share a service. These checks cover text parsing only. The additional services are candidates for separate licensing and player checks. Keep to the independent browser title route when authorization is uncertain.

YouTube, JioHotstar, Hotstar, Netflix, Prime Video, Amazon Prime Video, aha, ZEE5, SonyLIV, Amazon MX Player, Sun NXT, hoichoi, ManoramaMAX, ETV Win, Lionsgate Play, discovery+, Apple TV+, HBO Max, Hulu, Tubi, Peacock, Paramount+, Crunchyroll, MUBI, The Roku Channel, Pluto TV, Vimeo, Dailymotion, Twitch, Plex, Disney+, MX Player, Apple TV, JioCinema, Zee 5, Sony LIV, SunNXT, ETVWin, aha Video, Disney+ Hotstar, Jio Hotstar, Max, Airtel Xstream Play, Airtel Xstream, Xstream Play.

## Repeat locally

Run `python tools/companion_dock_test.py` with the local package and Playwright setup in STATUS.md. The optional `--live` run uses a public test movie label and real subtitle catalogs. It does not send the label of a private video. Raw local results are in build/local-checks. Never treat the intercepted host results as deployment approval.
