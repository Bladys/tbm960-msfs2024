# voix_windows.ps1 : dit les textes de outils/table_sons.py avec la voix anglaise deja installee dans Windows, dans essai/voix.
# Voix provisoires : pour essayer chez soi, a remplacer par des voix enregistrees avant toute publication.
$D = 'H:\TBM 980\TBM 960\TBM projet tempo'
$L = & "$D\venv\Scripts\python.exe" -X utf8 "$D\cockpit_d\g3000\outils\table_sons.py" | ConvertFrom-Json
Add-Type -AssemblyName System.Speech
$s = New-Object System.Speech.Synthesis.SpeechSynthesizer
$s.SelectVoice('Microsoft Zira Desktop'); $s.Volume = 100; $s.Rate = 1
$f = New-Object System.Speech.AudioFormat.SpeechAudioFormatInfo(44100, [System.Speech.AudioFormat.AudioBitsPerSample]::Sixteen, [System.Speech.AudioFormat.AudioChannel]::Mono)
foreach ($x in $L) { $s.SetOutputToWaveFile("$D\cockpit_d\g3000\essai\voix\$($x[0]).wav", $f); $s.Speak($x[1]) }
$s.SetOutputToNull(); $s.Dispose(); "$($L.Count) voix"
