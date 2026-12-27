# Essais dans le jeu : ecrit les .cfg de ce dossier (sous-dossier config) dans NOTRE avion installe (Community2024), rien d'autre.
# -Origine remet les fichiers du paquet compile. Les fichiers installes sont chiffres par Windows : on ecrit leur contenu, on ne les copie pas.
param([switch]$Origine)
$ErrorActionPreference = 'Stop'
$ici = Split-Path -Parent $MyInvocation.MyCommand.Path
$sous = 'rays-aircraft-tbm960-nez\SimObjects\Airplanes\Rays_TBM960_Nez\common\config'
$cible = Join-Path $env:LOCALAPPDATA "Packages\Microsoft.Limitless_8wekyb3d8bbwe\LocalCache\Packages\Community2024\$sous"
$paquet = Join-Path $ici "..\..\..\paquet\Packages\$sous"
if (-not (Test-Path $cible)) { "avion introuvable : $cible"; exit 2 }
if (-not (Test-Path $paquet)) { "paquet introuvable : $paquet"; exit 2 }
$source = if ($Origine) { $paquet } else { Join-Path $ici 'config' }
function Get-Empreinte([string]$f) { $h = [Security.Cryptography.SHA256]::Create(); [BitConverter]::ToString($h.ComputeHash([IO.File]::ReadAllBytes($f))) }
foreach ($n in 'flight_model.cfg', 'engines.cfg', 'systems.cfg') {
    $s = Join-Path $source $n; $c = Join-Path $cible $n
    if (-not (Test-Path $s)) { "$n : absent, laisse tel quel"; continue }
    $b = [IO.File]::ReadAllBytes($s); $avant = (Get-Item $c).Length
    if ($b.Length -ne $avant) { "{0,-18} REFUSE : {1} octets au lieu de {2}" -f $n, $b.Length, $avant; continue }
    [IO.File]::WriteAllBytes($c, $b)
    "{0,-18} {1} octets  {2}" -f $n, (Get-Item $c).Length, $(if ((Get-Empreinte $s) -eq (Get-Empreinte $c)) { 'ecrit, relu, juste' } else { 'FAUX' })
}
"fini " + (Get-Date -Format 'HH:mm:ss')
