# NoSpoil Companion · 0.8.1

This optional Chromium extension follows a permitted video or an independent clock. The separate NoSpoil Local extension and desktop edition still open local files without website access. Only process recordings and tracks you are authorized to use.

## From a playing movie to an SRT

1. Extract NoSpoil-companion-0.8.1.zip. On the Chrome or Edge extensions page, enable developer mode and choose Load unpacked on that folder. Use the toolbar action while your authorized player tab is active. No permanent player domain is granted.
2. For an owned or explicitly authorized ordinary web video, confirm permission and choose **Follow this tab**. Use one video with a finite duration. If several videos are loaded, play only the intended one before connecting. Open web components and same-origin embedded players can be detected. Other origins, closed components, protected media and ambiguous selections require a manual clock. The title is editable. The clock stays on device. Seeking and playback speed come from the player. A changed document, title or video ends the attachment. Choose **Read available track** for a single readable, enabled caption track in the selected language.
3. On a restricted service, enter the title yourself, type the position in seconds, choose the playback speed and use **Start manual clock**. Pause and realign after a seek, ad break or speed change. For Netflix, JioHotstar, Prime Video and YouTube this is a separate display only. Original player captions can still expose an answer first. No protected tracks, site accounts or network requests from the player are inspected.
4. For a missing track, select a language. Choose **All five public sources** for The Subtitle DB, Wikimedia Commons, Internet Archive, Blender Open Movies and NASA. Availability depends on the source and language. Confirm permission to share the query. Search sends the entered title and language to those providers. Requests also expose normal network metadata. Search results may include revealing release names. The Subtitle DB accepts an IMDb ID or title with an optional S01E02 suffix. Check movie, year, cut, episode, language, accessibility and source rights. Loading the wrong edition can shift every cue.
5. Choose **Load**, then **Show captions**. Adjust offset in milliseconds. Positive values delay captions. The companion defers while a native HTML caption track is showing. Use Alt+O in this window to hide captions. **Save original file** saves the loaded text. A track read from a web player is reconstructed from timed cues. Use **Timing editor** for reveal suggestions and approval, then load the reviewed local export. No external track is automatically spoiler-safe.
6. **Stop & clear** ends the session. Under **Access and credits**, revoke optional access. Close the original tab to end its temporary grant. Remove the extension through the same extensions page. Downloads are independent files.

**Find online** in the timing editor opens the same public search without attaching to a site. With permission, search for an exact title and use **Load** or **Auto-fetch**, then **Use in editor**. Close the dialog to end the search. If a source requires a download grant, use Companion or the optional desktop launcher described in README.md. The independent manual clock supports speeds from 0.5× to 2×.

## Online sources

[Subtitles provided by The Subtitle DB](https://thesubtitledb.org/) · [developer API](https://api.thesubtitledb.org/docs/api). Catalog availability and file rights vary by release. The first matching title can be wrong. Prefer the IMDb identifier when known. [Wikimedia Commons](https://commons.wikimedia.org/) supports TimedText tracks. Check file history, credits and attribution. [Internet Archive](https://archive.org/) results are filtered for items with selected CC or public domain metadata. This is a discovery aid. Verify the actual file rights separately. Download access can prompt for archive.org and its file hosts. These optional permissions persist until revoked. If the prompt is denied, use the source link or CLI. [Blender](https://durian.blender.org/wp-content/content/download.html) provides Sintel and [Tears of Steel](https://download.blender.org/demo/movies/ToS/subtitles/). The Blender index is local. [NASA](https://images.nasa.gov/) results require an English caption link. NASA tracks can be WebVTT. Choose Load once to grant the required file host for Archive, NASA or Blender.

### Automatic retrieval

Select the language and check **Automatically find captions** before or during Follow. Per attachment, this authorizes sending the title and language to public catalogs when no single usable track is readable. Checking the box can send the current tab title immediately. Use manual search if a title contains private information. Stop or a changed episode ends consent. **Auto-fetch** performs one check using the selected public source and the separate sharing confirmation. Automatic mode ranks exact normalized titles or IDs, checks available years and durations, skips missing grants and tries up to three candidate files. It cannot establish alignment or rule out a remake from incomplete metadata. It leaves display off until you select Show captions. Pick a source manually for other results. No keyed provider is charged by automatic mode.

## Optional keyed providers on Windows

[OpenSubtitles](https://blog.opensubtitles.com/opensubtitles/how-to-build-a-movie-subtitle-finder-cli-with-python-and-the-opensubtitles-api) and [SubSource](https://subsource.net/api-docs) require their own API keys and enforce provider limits. The integrations are experimental. No key is bundled. Never enter keys in a page, subtitle, issue or public file. Configure only your own authorized OPENSUBTITLES_API_KEY or SUBSOURCE_API_KEY in the helper process environment. Restart the browser from the intended environment for native messaging. For a CLI-only workflow no browser registration is needed.

Extract NoSpoil-jobs-0.8.1.zip to a private folder. Use Python 3.13 on Windows. Copy the Companion ID from the extensions page into the first command. Run only the actions you intend. Choose edge in place of chrome for Edge.

```powershell
$id = Read-Host 'NoSpoil Companion extension ID'
python register_helper.py plan chrome $id
python register_helper.py install chrome $id
```

This creates two files alongside the helper and a current-user native messaging registration for that browser and ID. It opens no listening port. Selecting a keyed provider requires optional nativeMessaging permission. Remove registration before deleting or moving this directory.

```powershell
python register_helper.py remove chrome $id
```

The helper validates the selected result by searching again before download. A changed result, unsupported host, multi-file archive, unclear language or missing key can stop a request. Requests count against provider limits. Standalone usage from the jobs directory follows.

```powershell
python subtitle_sources.py commons "Big Buck Bunny"
python subtitle_sources.py archive "Inane Debates"
python subtitle_sources.py opensubtitles "Sintel" --language en
python subtitle_sources.py subsource "Sintel" --language te
```

To retrieve a permitted file, repeat the matching command with `--id RETURNED_ID --output new-file.srt`. Keep the source attribution with the download. Search and subtitle files are private. No provider account or credentialed call was used for the release tests.

## Missing catalog entry

For authorized local audio or video you can create an unverified SRT draft offline. Install the separate pinned speech runtime and verified model files described in model-card.md. Select a single local audio stream. Use a code listed by python film_draft.py --help or mixed. For a second mixed pass put verified English and Telugu weights together with vad.gz. This worker processes long recordings in regions and retains source-relative times. It does not access a streaming player.

```powershell
python film_draft.py movie.mp4 movie.draft.srt --lang mixed --packs ./weights
```

Check every region, especially near cuts and unrecognized speech. The accompanying words JSON is private. A voiced cut is flagged review_cut. A region with zero words could be silence or a recognition failure. Start-time offsets, ambiguous audio tracks and invalid timestamps are rejected. The long-file path is separate from the short-clip correction workflow. The timing editor accepts tracks up to 8 MiB and the short-clip draft correction controls have a 180-second limit. Keep the original, correct the long transcript in an SRT editor and verify timing against the media.

## Handling a file that will not open

The original stays separate from the display copy. Companion first sends the exact decoded text to the local WebAssembly reader. A second pass for SRT can normalize a misplaced byte order mark, doubled line endings, alternate arrows, omitted milliseconds and an extra period after the ending milliseconds. The reader still checks ordering, text, duration and size. Invalid or empty blocks can prevent load. The compatibility pass does not repair a missing translation.

For a known legacy file, open **File encoding and compatibility**, choose the encoding and manually load it again. Automatic lookup never selects a legacy encoding. Check the displayed text and accents. **Save original file** keeps the bytes supplied to the reader. For captions obtained as strings from a player or metadata service it saves UTF-8 text. **Save compatible UTF-8 copy** appears only when conversion or formatting was needed. It creates a separate file for the offline editor. Stop clears the selection and the track. The controls do not install or modify a track in a streaming account.
