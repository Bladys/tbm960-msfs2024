# Pose la page de la tablette dans le paquet installe, sans recompiler (essais). usage : pose_page.ps1 -Dossier <dossier de la page>
param([string]$Dossier)
$ErrorActionPreference = "Stop"
$cible = "$env:LOCALAPPDATA\Packages\Microsoft.Limitless_8wekyb3d8bbwe\LocalCache\Packages\Community2024\rays-aircraft-tbm960-nez\html_ui\Pages\VCockpit\Instruments\Rays\TBM960\Tablette"
if (-not (Test-Path -LiteralPath $cible)) { "ARRET : la tablette n'est pas installee"; exit 2 }
foreach ($n in "TBM960_Tablette.html", "TBM960_Tablette.css", "TBM960_Tablette.js") {
  $s = Join-Path $Dossier $n; $d = Join-Path $cible $n
  [System.IO.File]::WriteAllBytes($d, [System.IO.File]::ReadAllBytes($s))
  "{0} : {1} octets, identique {2}" -f $n, (Get-Item -LiteralPath $d).Length, ((Get-FileHash -LiteralPath $d).Hash -eq (Get-FileHash -LiteralPath $s).Hash)
}
"page posee"
