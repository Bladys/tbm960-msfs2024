# Deplace des dossiers de travail de C: vers H:, puis met a leur place une jonction du meme nom : les scripts gardent leurs chemins, les fichiers sont sur H:
# usage : deplace_vers_h.ps1 -Source <dossier de travail sur C:> -Cible <dossier temporaire sur H:> -Noms a,b,c
param([string]$Source, [string]$Cible, [string]$Noms)
$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath $Source -PathType Container)) { throw "source absente : $Source" }
if ($Cible -notlike 'H:\TBM 980\TBM 960\TBM projet tempo*') { throw "cible inattendue : $Cible" }
New-Item -ItemType Directory -Force -Path $Cible | Out-Null
foreach ($n in $Noms.Split(',')) {
  $a = Join-Path $Source $n; $b = Join-Path $Cible $n; $t = Get-Date
  if (-not (Test-Path -LiteralPath $a -PathType Container)) { "absent : $n"; continue }
  if ((Get-Item -LiteralPath $a -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) { "deja deplace : $n"; continue }
  $avant = (Get-ChildItem -LiteralPath $a -Recurse -File -Force | Measure-Object Length -Sum)
  # 1. copie complete, sans rien retirer
  & robocopy.exe $a $b /E /COPY:DAT /DCOPY:DAT /MT:4 /R:1 /W:1 /NFL /NDL /NP /NJH /NJS | Out-Null
  if ($LASTEXITCODE -ge 8) { "ECHEC de la copie de $n (robocopy $LASTEXITCODE), rien n'est retire"; continue }
  $apres = (Get-ChildItem -LiteralPath $b -Recurse -File -Force | Measure-Object Length -Sum)
  if ($apres.Count -lt $avant.Count -or $apres.Sum -lt $avant.Sum) { "ECHEC : $n incomplet sur H: ($($apres.Count) / $($avant.Count) fichiers), rien n'est retire"; continue }
  # 2. la copie est complete : l'original est renomme, la jonction prend sa place, puis l'original est retire
  $vieux = "$a.a_retirer"
  try { Rename-Item -LiteralPath $a -NewName (Split-Path $vieux -Leaf) } catch { "OCCUPE : $n est en cours d'emploi, copie faite, original garde"; continue }
  New-Item -ItemType Junction -Path $a -Target $b | Out-Null
  if (-not (Test-Path -LiteralPath $a)) { Rename-Item -LiteralPath $vieux -NewName $n; "ECHEC de la jonction : $n remis en place"; continue }
  [IO.Directory]::Delete($vieux, $true)
  "{0} : {1} fichiers, {2:n0} Mo, {3:n0} s" -f $n, $avant.Count, ($avant.Sum / 1MB), ((Get-Date) - $t).TotalSeconds
}
"FINI $(Get-Date -Format HH:mm:ss)"
