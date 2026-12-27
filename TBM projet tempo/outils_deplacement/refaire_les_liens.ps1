# Remet en place les liens du dossier de travail de C: vers les dossiers de H:, au cas ou le dossier temporaire de C: a ete vide pendant une pause.
# Ne supprime rien et n'ecrase rien : cree seulement les liens absents (liste : liens.txt, un nom par ligne) et le petit fichier essai_env.sh.
# usage : refaire_les_liens.ps1 [-Source <dossier de travail sur C:>]
param([string]$Source = 'C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad', [string]$Cible = 'H:\TBM 980\TBM 960\TBM projet tempo')
$ErrorActionPreference = 'Stop'
$liste = Join-Path $PSScriptRoot 'liens.txt'; $env0 = Join-Path $PSScriptRoot 'essai_env.sh'
if (-not (Test-Path -LiteralPath $Source)) { New-Item -ItemType Directory -Force -Path $Source | Out-Null }
$faits = 0; $places = 0; $absents = 0
foreach ($n in (Get-Content -LiteralPath $liste | Where-Object { $_.Trim() })) {
  $n = $n.Trim(); $a = Join-Path $Source $n; $b = Join-Path $Cible $n
  if (-not (Test-Path -LiteralPath $b -PathType Container)) { "ABSENT SUR H: : $n"; $absents++; continue }
  if (Test-Path -LiteralPath $a) { $places++; continue }
  New-Item -ItemType Junction -Path $a -Target $b | Out-Null; $faits++
}
$e = Join-Path $Source 'essai_env.sh'
if (-not (Test-Path -LiteralPath $e)) { Copy-Item -LiteralPath $env0 -Destination $e; "essai_env.sh remis" }
"liens deja en place : $places ; liens refaits : $faits ; dossiers absents sur H: : $absents"
