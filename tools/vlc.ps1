$ErrorActionPreference='Stop'
$folder=Split-Path (Get-Command vlc.exe).Source
$env:PATH="$folder;$env:PATH"
$env:VLC_PLUGIN_PATH="$folder\plugins"
& "$env:WINDIR\Microsoft.NET\Framework\v4.0.30319\csc.exe" /nologo /platform:x86 /out:build\VlcProbe.exe tools\VlcProbe.cs
if ($LASTEXITCODE) {throw 'build'}
(Get-Item "$folder\libvlc.dll").VersionInfo.FileVersion | Set-Content evidence/libvlc-081.txt
Copy-Item research/lab/demo.nospoil.en.srt research/lab/చెల్లి.srt
& build/VlcProbe.exe research/lab/demo.mp4 research/lab/demo.srt research/lab/చెల్లి.srt | Tee-Object -FilePath evidence/libvlc-081.txt -Append
"exit=$LASTEXITCODE" | Add-Content evidence/libvlc-081.txt
exit $LASTEXITCODE
