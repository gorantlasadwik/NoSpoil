# Streaming player extension audit · 1 January 2027

Review of public code and vendor materials. No third-party extension was installed, run on a subscriber page or copied into NoSpoil. Git hashes below pin the reviewed versions. Store listings and watch-party marketing are claims by the publishers. No claim here is evidence of approval for NoSpoil. NoSpoil currently has zero verified Settings placements on the twelve requested services.

## What other extensions do

| Service | Evidence and mechanism | What the observation establishes |
|---|---|---|
| YouTube | [SponsorBlock 6.1.7](https://github.com/ajayyy/SponsorBlock/blob/fc7bfa2c81988b293742be96a29b354b4acc942c/src/content.ts#L1955) adds a button to a controls container. Its [mobile code](https://github.com/ajayyy/SponsorBlock/blob/fc7bfa2c81988b293742be96a29b354b4acc942c/src/content.ts#L462) follows mutations. [ImprovedTube](https://github.com/code-charity/youtube/blob/4e1c24d1bbf5d0ac98fcf76c53fe5bbcd5ef85c7/js%26css/web-accessible/www.youtube.com/player.js#L4854) locates a right-side control group. | High confidence in the source mechanism. A group alone does not guarantee the immediate sibling of Settings. GPL and separately licensed source used solely as references. |
| Netflix | [asbplayer](https://github.com/asbplayer/asbplayer/blob/f8e12da734c1c3630c068525213c34db2b3d22a3/extension/src/services/binding-behaviors/netflix-binding-behavior.ts) has a dedicated playback binding with event lifecycle and seek cancellation. | High confidence in the separate binding. No assurance of a Settings slot. AGPL source read for comparison only. |
| Prime Video | [Speed controller 1.4](https://github.com/hansonds/prime-video-speed-controller/blob/b57710dd048a9ac44b26047f5205c762d04f0182/prime-video-speed.user.js#L123) creates a separately positioned group. [asbplayer issue 464](https://github.com/asbplayer/asbplayer/issues/464) records a compatibility complaint. | A floating group can look integrated while being independent of the toolbar. The issue is a user report. No reuse licence assumed. |
| JioHotstar | [Hotstar speed controller 1.0](https://github.com/zakariakm/hotstar-video-speed-controller/blob/10e35e58fa8b91617bd882946206d092c38c330d/content.js#L43) watches changes and controls playback rate. The reviewed version includes a browser popup. | High confidence in the code. It does not demonstrate a live JioHotstar Settings button today. No reuse licence assumed. |
| aha | [Flickcall](https://www.flickcall.com/aha-watch-party) advertises a watch party and synchronized viewing. | Vendor claim only. No verified source placement or provider integration contract was identified. |
| ZEE5 | [ZEE5 Video Watch Party](https://chromewebstore.google.com/detail/zee5-video-watch-party/dahegllklicpkipnbdpddkjfkaimoedo) describes starting from a browser extension icon. | The listing does not establish in-player placement. No provider approval inferred. |

## Application to NoSpoil

[Chrome content scripts](https://developer.chrome.com/docs/extensions/develop/concepts/content-scripts) can share a page DOM while using an isolated JavaScript world. That explains the technical mechanism. A browser grant and a service integration agreement are separate requirements under PRD §§20–21 and T10.

Rechecked the [YouTube watch-page terms](https://www.youtube.com/static?template=terms) and [embed policy](https://developers.google.com/youtube/terms/required-minimum-functionality), [Netflix](https://help.netflix.com/legal/termsofuse), [JioHotstar](https://secure-media.hotstar.com/web-assets/prod/terms-production_IN.html), [Prime Video](https://www.primevideo.com/help?nodeId=202095490&view-type=content-only), [aha](https://www.aha.video/tc.html) and [ZEE5](https://www.zee5.com/termsofuse). These documents have different scopes. No documented third-party toolbar grant for this product was found. Prime Video's content protection provisions alone do not decide the question of UI customization. The project's separate approval requirement still applies. The [per-service decisions](companion-platforms-local.md) remain in force.

Keep the explicitly approved owner route. Test toolbar re-rendering, duplicate controls, Settings replacement, ambiguity, focus, stale media, original captions, ads, fullscreen and teardown. Require a provider-approved test page and scope for each production service before enabling it. Never treat a browser menu or owned fixture as a passed production service.

## Follow-up · 2 January 2027

Reviewed code for additional GitHub extensions after searching for player buttons, controls and browser extensions by service. The source review distinguishes menu registration from actual player placement.

| Implementation | Observed technique |
| --- | --- |
| [Speed controller manifest](https://github.com/9mit/speed-controller/blob/45dfac5f258cb378d868430be87874bf18d2c214/manifest.json) | Lists all twelve requested service families including the Xstream aliases and Amazon regions. [Panel placement](https://github.com/9mit/speed-controller/blob/45dfac5f258cb378d868430be87874bf18d2c214/content.js#L1462) and [fullscreen handling](https://github.com/9mit/speed-controller/blob/45dfac5f258cb378d868430be87874bf18d2c214/content.js#L1113) move a separate panel. The manifest alone establishes no live coverage. |
| [YouTube rewind and forward](https://github.com/mendz/youtube-fast-rewind-forward-buttons/blob/be297b6f0727d92b40f3c406adb0fa8217e5d76a/src/content/buttons/buttons.ts#L214) | Inserts buttons next to an existing control. A valid anchor can disappear or be repurposed during playback. NoSpoil now exercises those changes in an authorized player. |
| [Hotstar playback controller](https://github.com/navneetsn18/hotstar-playback-speed-controller/blob/53dc3d431ff985361c516649df18d6ccfc1b74f1/src/content/player-ui.js#L39) and [Hotstar video controls](https://github.com/shyamsai0611/hotstar-video-controls-extension/blob/bbf6f11e1fc603e70fc97d043cb12686c5c0d5f4/content.js#L110) | Positioned controls. These examples do not establish a stable Settings neighbor. |
| [Streaming speed control](https://github.com/yuslama/streaming-speed-control/blob/353ad7094c88fb566ac1ff393e0aa069948e1855/src/content/overlay-ui.js#L20) | Uses a floating speed interface on services including Netflix and Prime Video. |

No external script or code was bundled. NoSpoil uses a single local service table, the browser menu, temporary tab access and an independent caption window for all twelve. Site scripts, automatic timing and native player control remain outside this scope. See [service coverage](../docs/streaming-services.md) for the actual test matrix.

## Player buttons and settings rows · 2 January 2027

Reviewed the primary source at the commits below. Looked for the insertion point, what the control does and how it behaves after a layout change. No third-party extension was run or bundled.

| GitHub source | What its button actually does |
| --- | --- |
| [Better YouTube Shorts](https://github.com/ynshung/better-yt-shorts/blob/f1b97e1d9c505661616714101e4a16e45193a4d2/src/lib/ActionElement.ts#L68) | Adds an action at the start of a vertical column. The column can be outside the normal horizontal controls. |
| [Netflix Expanded](https://github.com/LokyStaz/Netflix-Expanded/blob/aa94eb2c4d697cd2d1c5e9825d5a43e4a9e144c1/netflix-expanded.user.js#L130) | Appends a button to a concrete player row class. This proves a historical implementation only. The code does not check adjacency to Settings or establish current compatibility. |
| [NetParty](https://github.com/velvetthunder15/netparty/blob/bd0e00f4c77c036849d3a496dd748c8fab6ab77b/extension/content.js#L2607) | Inserts on a title page near Play or More Info. Its wrapper handling and checks for stale controls address dynamic pages. The extension lists SonyLIV, JioHotstar, Netflix, YouTube and Prime Video. This is a different surface from the playback toolbar. |
| [Sun NXT Keyboard](https://github.com/MiltonAkash/sun-nxt-keyboard/blob/a6f8adeb2211823c0606f7f6222409c7860f9d0e/contents/sunnxt-keyboard.ts#L9) | Listens for keyboard commands. No Settings insertion demonstrated. |
| [SyncParty](https://github.com/AdityaT26/SyncParty/blob/26e7185d371d4fa8d833e51a3459f826aa2b5471/extension/content/overlay.js#L140) and [SkipX](https://github.com/coderkrishna45/SkipX/blob/16ea88b822ca3e19489541ccf9125722d2829a04/src/content/overlay.js#L580) | Mount independent layers. Use of a shadow tree does not establish attachment to Settings. |

The additional service-name searches for Airtel Xstream, hoichoi, Sun NXT, JioCinema, MX Player and SonyLIV turned up broad host lists, overlay implementations and unrelated tools. The initial GitHub search quota was reached. The follow-up used a later search window and pinned public source. No verified button-placement contract was located for the twelve services. This is a limited search and cannot prove no such contract exists.

**Result for NoSpoil** — The authorized extension can position its control outside a wrapped menu trigger and beside a video-linked toolbar button above or below the video midpoint. A vertical toolbar may place the two controls above and below one another. NoSpoil keeps the original gear and the menu under the host's ownership. The [browser records](../docs/proofs/libraries.txt) cover unmodified player distributions with owned media. They do not establish which player any subscription service uses.

### Tracking controls after the player loads

[YouTube Enhancer’s gear locator](https://github.com/YouTube-Enhancer/extension/blob/600f9c3d10c2c9073b374f549b948725482aea3c/scripts/demos/scenarios/playerQuality.ts#L54) and the [Prime Video Enhancer source](https://greasyfork.org/en/scripts/540762-prime-video-enhancer/code) show examples of classes and test IDs. [A Reddit report of transparent controls](https://www.reddit.com/r/youtube/comments/1xcw6ys/youtube_controls_become_transparent_only_when_im/) motivated the hidden duplicate case. A [Prime Video extension discussion](https://www.reddit.com/r/AmazonPrimeVideo/comments/1walbcs) describes adjusting subtitle placement. These user reports do not establish an integration contract.

The extension checks labels, tooltip text, SVG titles and button attributes inside an authorized single-video player. An upper row without an explicit association needs a recognized playback control alongside the candidate. A unique subtitle picker ranks below Settings. If two visible gears compete, the extension leaves the row alone. Local HTML tests establish behavior for those specific layouts only.

* [YouTube Enhancer’s container tracking](https://github.com/YouTube-Enhancer/extension/blob/600f9c3d10c2c9073b374f549b948725482aea3c/src/features/buttonController/containerTracking.ts#L60) waits for the controls and creates a group in the right-hand row. [Ordering](https://github.com/YouTube-Enhancer/extension/blob/600f9c3d10c2c9073b374f549b948725482aea3c/src/features/buttonController/buttonOrder.ts#L64) handles features arriving at different times. Being in the same row leaves the exact neighbor dependent on the current layout.
* [Netflix Dual Subtitles](https://github.com/japgolly/netflix_dual_subtitles/blob/dc53973e70a31ad67b27866c223cdf87163603db/content.js#L111) checks several groups of controls for visibility when positioning an overlay. This does not show adjacent placement.
* NoSpoil uses explicit associations and a single visible control on authorized players. Verification includes the original menu opening, keyboard access, geometry after a replacement and removal. On a public service, a visible Settings label establishes a test opportunity only. The extension requires provider permission before it may insert a control under sections 20–21 and T10 of this PRD. The [rendered browser observations](../docs/streaming-services.md#compact-caption-box) use a separate controller.
