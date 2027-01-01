$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Speech
$dir=Join-Path $PSScriptRoot 'lab/review30'
[void][IO.Directory]::CreateDirectory($dir)
$s=[System.Speech.Synthesis.SpeechSynthesizer]::new()
$voices=@('Microsoft David Desktop','Microsoft Hazel Desktop','Microsoft Zira Desktop')
$i=0
try{
 foreach($row in (Import-Csv -Delimiter "`t" -LiteralPath "$PSScriptRoot/review30.tsv")){
  foreach($field in 'prior','setup','answer'){
   $s.SelectVoice($voices[([int]$row.group+[int]($field -eq 'prior'))%3])
   $s.Rate=1
   $s.SetOutputToWaveFile("$dir/$i-$field.wav")
   $s.Speak($row.$field)
   $s.SetOutputToNull()
  }
  $i++
 }
 if($i -ne 30){throw 'Expected 30 examples'}
}finally{$s.Dispose()}
"Prepared $i private synthetic examples"
