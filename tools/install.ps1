[CmdletBinding()]
param(
 [ValidateSet('install','rollback','remove','status')] [string]$Action='status',
 [string]$Root=(Join-Path $env:LOCALAPPDATA 'NoSpoil'),
 [string]$Archive=(Join-Path $PSScriptRoot '..\build\NoSpoil-desktop-0.8.1.zip'),
 [string]$ExpectedHash
)
$ErrorActionPreference='Stop'
$rootPath=$ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Root)
$statePath=Join-Path $rootPath 'versions.json'
$launcher=Join-Path $rootPath 'NoSpoil.cmd'
function Assert-PlainPath([string]$Path){
 if((Test-Path -LiteralPath $Path) -and ((Get-Item -Force -LiteralPath $Path).Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'Refusing a linked package path'}
}
function Save-VersionState($State){
 $tmp=Join-Path $rootPath ([guid]::NewGuid().ToString()+'.tmp')
 [IO.File]::WriteAllText($tmp,($State | ConvertTo-Json -Depth 6))
 if(Test-Path -LiteralPath $statePath){[IO.File]::Replace($tmp,$statePath,(Join-Path $rootPath 'versions.previous.json'))}
 else{[IO.File]::Move($tmp,$statePath)}
}
function Write-Launcher([string]$Id){
 if($Id -notmatch '^[a-f0-9]{64}$'){throw 'Invalid version'}
 $content='@echo off'+"`r`n"+'call "%~dp0'+$Id+'\NoSpoil.cmd"'+"`r`n"
 [IO.File]::WriteAllText($launcher,$content)
}
Assert-PlainPath $rootPath
Assert-PlainPath $statePath
Assert-PlainPath $launcher
Assert-PlainPath (Join-Path $rootPath 'versions.previous.json')
if(!(Test-Path -LiteralPath $statePath) -and (Test-Path -LiteralPath (Join-Path $rootPath 'versions.previous.json'))){throw 'Unmanaged backup'}
$versions=@()
if(Test-Path -LiteralPath $statePath){
 $state=Get-Content -Raw -LiteralPath $statePath | ConvertFrom-Json
 if($state.product -ne 'NoSpoil-1'){throw 'Unknown installation'}
 $versions=@($state.versions)
}elseif(Test-Path -LiteralPath $launcher){throw 'Existing launcher is unmanaged'}
$finder=@('Online lookup.cmd','catalog.py','subtitle_sources.py','speech-packs.json','companion.html','companion.js','companion.css','platforms.js','align.js')
$allowed=$finder+@('languages.js','app.js','index.html','landscape.svg','LICENSE','local.js','NoSpoil.cmd','nospoil.exe','NOTICE.md','README.md','sbom.json','style.css','worker-source.js')
foreach($v in $versions){
 if($v.id -notmatch '^[a-f0-9]{64}$'){throw 'Invalid install state'}
 $dir=Join-Path $rootPath $v.id
 Assert-PlainPath $dir
 foreach($item in $v.files){
  if($allowed -notcontains $item.name){throw 'Unexpected file'}
  $file=Join-Path $dir $item.name
  Assert-PlainPath $file
  if((Get-FileHash -LiteralPath $file).Hash -ne $item.digest){throw 'Modified package. Preserve and inspect manually.'}
 }
}
if($Action -eq 'install'){
 $Archive=(Get-Item -LiteralPath $Archive -ErrorAction Stop).FullName
 $id=(Get-FileHash -LiteralPath $Archive).Hash.ToLowerInvariant()
 if($id -ne $ExpectedHash){throw 'Supply the verified SHA256 via -ExpectedHash'}
 $dest=Join-Path $rootPath $id
 if(@($versions | Where-Object {$_.id -eq $id}).Count){throw 'Version already installed'}
 if(Test-Path -LiteralPath $dest){throw 'Version path conflict'}
 Add-Type -AssemblyName System.IO.Compression.FileSystem
 $zip=[IO.Compression.ZipFile]::OpenRead([IO.Path]::GetFullPath($Archive))
 try{
  $names=@()
  foreach($entry in $zip.Entries){
   if($allowed -notcontains $entry.FullName -or $names -contains $entry.FullName -or $entry.Length -gt 16777216){throw 'Invalid package entry'}
   $names+=$entry.FullName
  }
  if($names -contains 'companion.html'){
   $reader=[IO.StreamReader]::new($zip.GetEntry('companion.html').Open())
   try{$html=$reader.ReadToEnd()}finally{$reader.Dispose()}
   $expected=$allowed.Count
   foreach($asset in @('platforms.js','align.js')){
    if($names -notcontains $asset){
     if($html.Contains($asset)){
      if($asset -eq 'platforms.js'){throw 'Missing platform routes'}
      throw "Missing lookup asset $asset"
     }
     $expected--
    }
   }
   if($names.Count -ne $expected){throw 'Incomplete lookup package'}
  }elseif($names.Count -ne $allowed.Count){
   foreach($item in $finder){if($names -contains $item){throw 'Incomplete lookup package'}}
   $expected=$allowed.Count-$finder.Count
   if($names -notcontains 'languages.js'){$expected--}
   if($names.Count -ne $expected){throw 'Incomplete package'}
   $reader=[IO.StreamReader]::new($zip.GetEntry('index.html').Open())
   try{
    $html=$reader.ReadToEnd()
    if($html.Contains('id="findOnline"')){throw 'Missing lookup files'}
    if($html.Contains('languages.js') -and $names -notcontains 'languages.js'){throw 'Missing language selector'}
   }finally{$reader.Dispose()}
  }
  [void][IO.Directory]::CreateDirectory($dest)
  $files=@()
  foreach($entry in $zip.Entries){
   $file=Join-Path $dest $entry.FullName
   [IO.Compression.ZipFileExtensions]::ExtractToFile($entry,$file)
   $files+=@{name=$entry.FullName;digest=(Get-FileHash -LiteralPath $file).Hash}
  }
 }finally{$zip.Dispose()}
 $versions=@(@{id=$id;files=$files})+$versions
 Save-VersionState @{product='NoSpoil-1';versions=$versions}
 Write-Launcher $id
}elseif($Action -eq 'rollback'){
 if($versions.Count -lt 2){throw 'No previous package'}
 $versions[0],$versions[1]=$versions[1],$versions[0]
 Save-VersionState @{product='NoSpoil-1';versions=$versions}
 Write-Launcher $versions[0].id
}elseif($Action -eq 'remove' -and $versions.Count){
 foreach($v in $versions){
  $dir=Join-Path $rootPath $v.id
  foreach($item in $v.files){[IO.File]::Delete((Join-Path $dir $item.name))}
  if(-not [IO.Directory]::GetFileSystemEntries($dir).Length){[IO.Directory]::Delete($dir)}
 }
 [IO.File]::Delete($launcher)
 [IO.File]::Delete($statePath)
 [IO.File]::Delete((Join-Path $rootPath 'versions.previous.json'))
 $versions=@()
}
"Installed versions: $($versions.Count)"
if($versions.Count){"Current: $($versions[0].id)"}

