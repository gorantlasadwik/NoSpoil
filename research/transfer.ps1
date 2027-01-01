$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Speech
$s=[System.Speech.Synthesis.SpeechSynthesizer]::new()
$voices=@('Microsoft Hazel Desktop','Microsoft Zira Desktop','Microsoft David Desktop')
$phrases=@('They were waiting for','the school bus','The message was from','our music teacher','We finally found','the missing key')
try{
 for($i=0;$i -lt $voices.Length;$i++){
   $s.SelectVoice($voices[$i])
   $s.Rate=$i-1
   for($j=0;$j -lt $phrases.Length;$j++){
     $s.SetOutputToWaveFile("$PSScriptRoot\lab\transfer-$i-$j.wav")
     $s.Speak($phrases[$j])
     $s.SetOutputToNull()
   }
 }
}finally{$s.Dispose()}
