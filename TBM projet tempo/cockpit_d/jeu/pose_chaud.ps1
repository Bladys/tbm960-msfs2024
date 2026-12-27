# Pose des fichiers de meme taille dans la copie d'essai installee, jeu ouvert, sans recompiler.
# usage : pose_chaud.ps1 -Dossier <dossier dont les sous-dossiers sont ceux du paquet>
param([string]$Dossier)
$ErrorActionPreference = "Stop"
$cible = "$env:LOCALAPPDATA\Packages\Microsoft.Limitless_8wekyb3d8bbwe\LocalCache\Packages\Community2024\rays-aircraft-tbm960-cockpit"
if (-not (Test-Path -LiteralPath $cible)) { "ARRET : la copie d'essai n'est pas installee"; exit 2 }
$base = (Resolve-Path -LiteralPath $Dossier).Path.TrimEnd('\')
$tous = @(Get-ChildItem -LiteralPath $base -Recurse -File)
$faux = 0
foreach ($f in $tous) {
  $r = $f.FullName.Substring($base.Length + 1); $d = Join-Path $cible $r
  if (-not (Test-Path -LiteralPath $d)) { "absent du paquet installe : $r"; $faux++; continue }
  $t = (Get-Item -LiteralPath $d).Length
  if ($t -ne $f.Length) { "taille differente : $r installe $t, nouveau $($f.Length)"; $faux++ }
}
if ($faux) { "ARRET : $faux fichier(s) refuse(s), rien n'a ete pose"; exit 3 }
foreach ($f in $tous) {
  $r = $f.FullName.Substring($base.Length + 1); $d = Join-Path $cible $r
  [System.IO.File]::WriteAllBytes($d, [System.IO.File]::ReadAllBytes($f.FullName))
  "{0} : {1} octets, identique {2}" -f $r, (Get-Item -LiteralPath $d).Length, ((Get-FileHash -LiteralPath $d).Hash -eq (Get-FileHash -LiteralPath $f.FullName).Hash)
}
"$($tous.Count) fichier(s) poses"
