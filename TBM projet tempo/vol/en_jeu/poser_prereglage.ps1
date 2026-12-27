# Essais dans le jeu : ecrit un fichier .cfg dans UN de nos avions d'essai installes (TBM960_Essai_*), meme taille a l'octet pres (complete par des espaces).
param([string]$Nom, [string]$Fichier, [string]$Source, [switch]$Taille)
$ErrorActionPreference = 'Stop'
if ($Nom -notmatch '^TBM960_Essai_[A-Z0-9]+$') { "nom refuse : $Nom"; exit 2 }
$c = Join-Path $env:LOCALAPPDATA "Packages\Microsoft.Limitless_8wekyb3d8bbwe\LocalCache\Packages\Community2024\rays-aircraft-tbm960-nez\SimObjects\Airplanes\Rays_TBM960_Nez\presets\Rays\$Nom\config\$Fichier"
if (-not (Test-Path $c)) { "introuvable : $c"; exit 2 }
$b = [IO.File]::ReadAllBytes($Source); $n = (Get-Item $c).Length
if ($b.Length -gt $n -and -not $Taille) { "trop long : $($b.Length) octets pour $n"; exit 3 }
$d = New-Object byte[] ([Math]::Max($n, $b.Length)); for ($i = 0; $i -lt $d.Length; $i++) { $d[$i] = 32 }; [Array]::Copy($b, $d, $b.Length)
[IO.File]::WriteAllBytes($c, $d)
"$Nom\$Fichier : $((Get-Item $c).Length) octets, relu : " + ([Convert]::ToBase64String([IO.File]::ReadAllBytes($c)) -eq [Convert]::ToBase64String($d)) + ' ' + (Get-Date -Format 'HH:mm:ss')
