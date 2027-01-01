$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Speech
$s=[System.Speech.Synthesis.SpeechSynthesizer]::new()
$s.SelectVoice("Microsoft David Desktop")
$s.Rate=1
$phrases=@('Who was the witness?', 'My sister was the witness.', 'It was', 'my sister.', 'The only witness was', 'I stopped', 'to get a coffee.', 'The train is leaving.', 'Who saw the robbery?')
for ($i=0; $i -lt $phrases.Count; $i++) {
 $s.SetOutputToWaveFile("$PSScriptRoot\lab\$i.wav")
 $s.Speak($phrases[$i])
 $s.SetOutputToNull()
}
$s.Dispose()
