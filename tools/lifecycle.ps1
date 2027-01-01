param([switch]$Playback,[string]$PreviousArchive)
$ErrorActionPreference='Stop'
$root=Join-Path (Resolve-Path build).Path ('trial-'+[guid]::NewGuid())
$pkg=(Resolve-Path build/NoSpoil-desktop-0.8.0.zip).Path
$hash=(Get-FileHash $pkg).Hash.ToLowerInvariant()
$installer=Join-Path $PSScriptRoot install.ps1
if($PreviousArchive){
 $previous=(Get-FileHash -LiteralPath $PreviousArchive).Hash.ToLowerInvariant()
 if($previous -eq $hash){throw 'Identical build'}
 & $installer install -Root $root -Archive $PreviousArchive -ExpectedHash $previous
 & (Join-Path $root "$previous\nospoil.exe") project fixtures/witness.srt (Join-Path $root 'user-project.json') fixture-v1 en 1:4:15100000
 if($LASTEXITCODE){throw 'Previous project creation failed'}
}
& $installer install -Root $root -Archive $pkg -ExpectedHash $hash
$project=Join-Path $root 'user-project.json'
if(!$PreviousArchive){Copy-Item -LiteralPath fixtures/golden.json -Destination $project}
$projectDigest=(Get-FileHash $project).Hash
$exe=Join-Path $root "$hash\nospoil.exe"
& $exe validate fixtures/witness.srt $project
if($LASTEXITCODE){throw 'Installed CLI failed'}
$out=Join-Path $root 'user.srt'
& $exe export fixtures/witness.srt $project $out
if((Get-FileHash $out).Hash -ne (Get-FileHash fixtures/expected.srt).Hash){throw 'Golden mismatch'}
if($Playback){
 $before=(Get-FileHash -LiteralPath research/lab/demo.srt).Hash
 $env:NOSPOIL_TEST_PAGE=Join-Path $root "$hash\index.html"
 try{
  python tools/browser_test.py
  if($LASTEXITCODE){throw 'Installed browser checks failed'}
  & "$PSScriptRoot/vlc.ps1" 2>research/lab/vlc-final.log
  if($LASTEXITCODE){throw 'LibVLC failed'}
  if((Get-FileHash -LiteralPath research/lab/demo.srt).Hash -ne $before){throw 'Source modified'}
  'PASS original digest unchanged through viewer, edit, export and LibVLC switch'
 }finally{Remove-Item Env:NOSPOIL_TEST_PAGE -ErrorAction SilentlyContinue}
}
if($PreviousArchive){
 $next=$hash
 $hash=$previous
}else{
$upgrade=Join-Path $root 'repack.zip'
Add-Type -AssemblyName System.IO.Compression.FileSystem
[IO.Compression.ZipFile]::CreateFromDirectory((Resolve-Path build/desktop).Path,$upgrade)
$next=(Get-FileHash $upgrade).Hash.ToLowerInvariant()
if($hash -eq $next){throw 'Missing second archive'}
& $installer install -Root $root -Archive $upgrade -ExpectedHash $next
}
if(!(Get-Content (Join-Path $root NoSpoil.cmd) -Raw).Contains($next)){throw 'Switch failed'}
& $installer rollback -Root $root
if(!(Get-Content (Join-Path $root NoSpoil.cmd) -Raw).Contains($hash)){throw 'Rollback failed'}
& (Join-Path $root "$hash\nospoil.exe") validate fixtures/witness.srt $project
if($LASTEXITCODE){throw 'Rollback project failed'}
& $installer remove -Root $root
if((Get-FileHash $project).Hash -ne $projectDigest){throw 'Project changed'}
foreach($entry in @($hash,$next,'versions.json','versions.previous.json','NoSpoil.cmd')){
 if(Test-Path -LiteralPath (Join-Path $root $entry)){throw 'Managed installation file left'}
}
if(Test-Path -LiteralPath $exe){throw 'Executable left'}
if((Get-FileHash $out).Hash -ne (Get-FileHash fixtures/expected.srt).Hash){throw 'Export changed'}
"PASS clean directory install, $hash to $next, rollback and removal with user files intact"
