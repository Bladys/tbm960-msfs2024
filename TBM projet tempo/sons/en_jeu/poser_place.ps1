# Remplit une place de reserve de l'avion d'essai installe (Essai S1 a S6), fichier par fichier, sans changer aucune taille. Le jeu peut rester ouvert.
param([string]$Code)
$ErrorActionPreference = 'Stop'
if ($Code -notmatch '^S[1-6]$') { "code refuse"; exit 2 }
$src = Join-Path (Split-Path -Parent $MyInvocation.MyCommand.Path) "places\$Code"
$dst = Join-Path $env:LOCALAPPDATA "Packages\Microsoft.Limitless_8wekyb3d8bbwe\LocalCache\Packages\Community2024\rays-aircraft-tbm960-nez\SimObjects\Airplanes\Rays_TBM960_Nez\presets\Rays\TBM960_Essai_$Code\sound"
$n = 0; $faux = 0
foreach ($f in Get-ChildItem $src -File) {
  $c = Join-Path $dst $f.Name
  if (-not (Test-Path $c) -or (Get-Item $c).Length -ne $f.Length) { "taille differente ou absent : $($f.Name)"; $faux++; continue }
  [IO.File]::WriteAllBytes($c, [IO.File]::ReadAllBytes($f.FullName)); $n++
}
"$Code : $n fichiers ecrits, $faux refuse(s) $(Get-Date -Format 'HH:mm:ss')"
