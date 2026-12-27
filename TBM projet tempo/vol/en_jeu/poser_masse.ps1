# Essais de masse dans le jeu : ecrit une petite variante dans le flight_model.cfg du prereglage installe, a la meme taille que l'original (complete par des espaces).
# poser_masse.ps1 -Code M1 : pose masse\M1.cfg ; -Code origine : remet le fichier d'origine
param([string]$Code)
$ErrorActionPreference = 'Stop'
if ($Code -notmatch '^[A-Za-z0-9]+$') { "code refuse"; exit 2 }
$src = Join-Path $PSScriptRoot "masse\$Code.cfg"; $org = Join-Path $PSScriptRoot 'masse\origine.cfg'
$c = Join-Path $env:LOCALAPPDATA 'Packages\Microsoft.Limitless_8wekyb3d8bbwe\LocalCache\Packages\Community2024\rays-aircraft-tbm960-nez\SimObjects\Airplanes\Rays_TBM960_Nez\presets\Rays\TBM960_Nez\config\flight_model.cfg'
$n = (Get-Item $org).Length; $b = [IO.File]::ReadAllBytes($src)
if ($b.Length -gt $n) { "trop long : $($b.Length) octets pour $n"; exit 3 }
$d = New-Object byte[] $n; for ($i = 0; $i -lt $n; $i++) { $d[$i] = 32 }; [Array]::Copy($b, $d, $b.Length)
[IO.File]::WriteAllBytes($c, $d)
"pose $Code : $((Get-Item $c).Length) octets, relu : " + ([Convert]::ToBase64String([IO.File]::ReadAllBytes($c)) -eq [Convert]::ToBase64String($d)) + ' ' + (Get-Date -Format 'HH:mm:ss')
