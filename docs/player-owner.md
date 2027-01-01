# NoSpoil player integration

Extract the whole archive, then open **player.html** in a current desktop Chromium browser. Choose a local video, then a matching UTF-8 SRT or VTT file. Ensure you have permission to use both. Check the edition and timing, then confirm to enable the button immediately before Settings. Use Enter, Space or click to toggle it. Escape on the subtitle button hides the captions. Uncheck confirmation to remove it. Clear releases both files.

The check runs in local workers. This player shows the supplied track at its original timestamps. To change reveal timing, inspect suggestions and export an approved track from the NoSpoil editor first. NoSpoil cannot confirm a matching edition solely from duration. Use one reviewed language track at a time. The player refuses captions extending beyond the video. Use the full editor for repairs and adjustments.

## Integrating into your own HTML player

Include settings.css, set the player container to position relative, and supply the actual Settings button inside the player. Import the ES module from your own bundle. Supply a stable edition ID, same-speed reviewed schedule sorted by start in microseconds, and a live authorization callback. The owner supplies the permission and identity checks. Never rely on a title alone.

```js
import { mountSettings } from "./sdk.mjs"
const ui = mountSettings({
  host: "owned-html", player, video, settings,
  track: { mediaId: reviewedEdition, reviewed: true, rate: 1, spans },
  mediaId: () => playerState.currentEdition,
  allowed: () => user.enabled && playerState.hasRights && !playerState.inAd
})
```

Each span has integer start and end times and plain text. The viewer opts in with the new button. Frame callbacks drive rendering where supported. On host state changes, call ui.refresh() immediately, including while paused. Call ui.off() to clear the display, or ui.destroy() before removing the player, inserting ads, withdrawing permission or changing media. Mount again after fresh validation and consent. A change to speed, source or toolbar invalidates the mount. Native subtitles take priority. They are never hidden. Fullscreen must include the whole player. Picture-in-picture and hidden documents suspend captions and require another click.

Use the size variables --nosp-control-size, --nosp-font-size and --nosp-bottom to match the player. This reference implementation requires one ordinary HTML video and a light DOM toolbar. The owner must handle exceptional layouts, native caption accessibility and language-specific reading validation. The module does not inject into other sites, infer permission or enable a streaming provider. All six service identifiers remain denied. The browser extension and this owner integration should be used separately.

The local player is an unpublished test package. See LICENSE, NOTICE.md and sbom.json for the underlying NoSpoil build. The package adds first-party HTML, CSS, JavaScript and the owner SDK without adding dependencies.
