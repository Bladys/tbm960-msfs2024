# Pose le fichier de sons d'essai dans l'avion installe (meme taille). "-Origine" remet celui d'origine.
param([switch]$Origine)
$ici = Split-Path -Parent $MyInvocation.MyCommand.Path
$dst = Join-Path $env:LOCALAPPDATA 'Packages\Microsoft.Limitless_8wekyb3d8bbwe\LocalCache\Packages\Community2024\rays-aircraft-tbm960-nez\SimObjects\Airplanes\Rays_TBM960_Nez\common\sound\sound.xml'
$src = Join-Path $ici 'sound.xml'
if ($Origine) { $src = Join-Path $ici '..\..\avion\projet\paquet\PackageSources\SimObjects\Airplanes\Rays_TBM960_Nez\common\sound\sound.xml' }
$b = [IO.File]::ReadAllBytes($src)
if ($b.Length -ne 18969) { "taille $($b.Length) : refuse"; exit 1 }
[IO.File]::WriteAllBytes($dst, $b)
"pose : $((Get-Item $dst).Length) octets, $((Get-Item $dst).LastWriteTime)"
