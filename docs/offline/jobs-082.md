# Jobs 0.8.2 for NoSpoil 0.8.0

This patch updates the Windows Jobs folder only. Keep your previous folder and projects. Close Jobs, extract the new ZIP into a separate directory and start workbench.py there. Use the same verified local packs. To roll back, close the new copy and reopen the previous folder. If you registered the optional native helper, remove its registration before switching folders and register it again in the selected folder.

In mixed Telugu and English mode, the short draft and film workers can retry a short English opening near a pause. A retry needs a matching Telugu reading and two matching English passes. Look for rechecked_opening in the words JSON. Check names, digits and timings against the recording before use. A numeral in the draft can represent several spoken words. These times are provisional.

## Slower processors

The opt-in delayed preview now has a single-pass mode. From this extracted folder, use a real-time source of raw mono signed little-endian 16-bit PCM at 16 kHz. In **cmd.exe** with Python 3.13, NumPy, PyAV, TinyASR 0.3.0 and the verified English pack plus VAD installed, run the following on an authorized local file. Adjust paths and use an installed FFmpeg. PowerShell versions that convert pipe bytes to text are unsuitable.

```bat
ffmpeg -v error -re -i "clip.wav" -ar 16000 -ac 1 -f s16le - | python streaming.py --packs "packs" --language en --delayed-preview --phrases
```

Each JSON commit is draft text. The first and last word delays in milliseconds are first_word_delay_ms and delay_ms. Both measure from estimated word end and exclude upstream capture delay. buffered_ms is audio waiting for a phrase break. forced_cuts counts boundaries without a reliable pause. Recheck words around those cuts. The decoder processes one language, buffers up to three seconds (Telugu 5.6 seconds) plus decoding and queue time, and sends no interim text in this mode. Omit --phrases for the original incremental preview. Stop with Ctrl+C. The command never writes subtitles or changes a player.

The PCM preview may fall behind or stop on a busy CPU. Keep Original available. Use offline processing for a complete review copy. This patch keeps the 0.8.0 timing engine and never enables automatic edits.
