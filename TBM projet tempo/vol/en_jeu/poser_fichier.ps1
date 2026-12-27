# Essais dans le jeu : remplace UN fichier texte de notre paquet installe, meme taille a l'octet pres (complete par des espaces). Refuse tout autre dossier.
param([string]$Relatif, [string]$Source)
$ErrorActionPreference = 'Stop'
$r = Join-Path $env:LOCALAPPDATA "Packages\Microsoft.Limitless_8wekyb3d8bbwe\LocalCache\Packages\Community2024\rays-aircraft-tbm960-nez\SimObjects\Airplanes\Rays_TBM960_Nez"
if ($Relatif -match '\.\.') { "chemin refuse"; exit 2 }
$c = Join-Path $r $Relatif; if (-not (Test-Path -LiteralPath $c)) { "introuvable : $c"; exit 2 }
$b = [IO.File]::ReadAllBytes($Source); $n = (Get-Item -LiteralPath $c).Length; if ($b.Length -gt $n) { "trop long : $($b.Length) octets pour $n"; exit 3 }
$d = New-Object byte[] $n; for ($i = 0; $i -lt $n; $i++) { $d[$i] = 32 }; [Array]::Copy($b, $d, $b.Length); [IO.File]::WriteAllBytes($c, $d)
"$Relatif : $((Get-Item -LiteralPath $c).Length) octets, relu : " + ([Convert]::ToBase64String([IO.File]::ReadAllBytes($c)) -eq [Convert]::ToBase64String($d)) + ' ' + (Get-Date -Format 'HH:mm:ss')
