$ErrorActionPreference='Stop'
mpv.exe --version | Set-Content evidence/mpv.txt
mpv.exe --no-config --load-scripts=no --sub-auto=no --audio=no --vo=null --terminal=yes --script=adapters/mpv/nospoil.lua --script=tools/mpv_test.lua --sub-file=research/lab/demo.srt research/lab/demo.mp4 research/lab/new.mp4 2>&1 | ForEach-Object {if("$_" -match "NSCHECK|Error|error"){ "$_" | Add-Content evidence/mpv.txt }}
"exit=$LASTEXITCODE" | Add-Content evidence/mpv.txt
Get-Content evidence/mpv.txt -Tail 10
