# une_voix.ps1 fichier « texte » : une seule voix de plus, avec les memes reglages que voix_windows.ps1
param([string]$Nom, [string]$Texte)
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft Zira Desktop'); $s.Volume = 100; $s.Rate = 1
$f = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(44100, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
$s.SetOutputToWaveFile("H:\TBM 980\TBM 960\TBM projet tempo\cockpit_d\g3000\essai\voix\$Nom.wav", $f); $s.Speak($Texte); $s.SetOutputToNull(); $s.Dispose(); "voix $Nom"
