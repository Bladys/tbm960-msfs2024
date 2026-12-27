# Installe (ou retire, -Retirer) la copie d'essai du cockpit a cote du TBM 960 livre, sans y toucher.
#   clic droit, "Executer avec PowerShell"   ou   powershell -ExecutionPolicy Bypass -File installer.ps1
# Le jeu doit etre ferme. Le script ne touche qu'au dossier rays-aircraft-tbm960-nez : pour retirer l'avion, effacer ce dossier.
# Si le dossier des extensions n'est pas trouve tout seul : -Extensions "chemin du dossier Community2024"
param([string]$Extensions = "", [string]$Dossier = "H:\TBM 980\TBM 960\TBM projet tempo\cockpit_d\integration\projet\paquet", [string]$Nom = "rays-aircraft-tbm960-cockpit", [switch]$Retirer)
$ErrorActionPreference = "Stop"; if ($Nom -notlike "rays-aircraft-tbm960-cockpit*") { "ARRET : nom refuse : $Nom"; exit 8 }; $source = Join-Path $Dossier "Packages\$Nom"
if (-not (Test-Path -LiteralPath (Join-Path $source "layout.json"))) { "ARRET : paquet pas encore compile. Lancer d'abord compiler.ps1"; exit 2 }
if (Get-Process FlightSimulator2024 -ErrorAction SilentlyContinue) { "ARRET : fermer d'abord le jeu"; exit 3 }
if (-not $Extensions) {
  # version du Store ou version Steam : on prend celle qui a servi en dernier
  $reglages = "$env:LOCALAPPDATA\Packages\Microsoft.Limitless_8wekyb3d8bbwe\LocalCache\UserCfg.opt", "$env:APPDATA\Microsoft Flight Simulator 2024\UserCfg.opt" |
    Where-Object { Test-Path -LiteralPath $_ } | Sort-Object { (Get-Item -LiteralPath $_).LastWriteTime } -Descending
  foreach ($r in $reglages) {
    $m = Select-String -LiteralPath $r -Pattern '^\s*InstalledPackagesPath\s+"(.+)"' | Select-Object -First 1
    if ($m) { foreach ($d in "Community2024", "Community") { $q = Join-Path $m.Matches[0].Groups[1].Value $d; if (-not $Extensions -and (Test-Path -LiteralPath $q)) { $Extensions = $q } } }
  }
}
if (-not $Extensions -or -not (Test-Path -LiteralPath $Extensions)) { "ARRET : dossier Community2024 introuvable. Le donner avec -Extensions"; exit 4 }
$cible = Join-Path $Extensions $nom
if (Test-Path -LiteralPath $cible) {
  $fiche = Join-Path $cible "manifest.json"
  if ((Get-Item -LiteralPath $cible -Force).LinkType -or -not (Test-Path -LiteralPath $fiche) -or (Get-Content -Raw -LiteralPath $fiche) -notmatch '"creator"\s*:\s*"Rays"') { "ARRET : $cible existe deja et n'est pas une copie de ce paquet"; exit 5 }
  if ($Retirer) { Remove-Item -LiteralPath $cible -Recurse -Force; "RETIRE : $cible"; exit 0 }
  "une ancienne copie est la : elle est mise a jour"
}
$taille = (Get-ChildItem -LiteralPath $source -Recurse -File | Measure-Object Length -Sum).Sum
if ((Get-Item -LiteralPath $Extensions).PSDrive.Free -lt $taille + 2GB) { "ARRET : pas assez de place sur le disque du jeu ($([math]::Round($taille / 1e9, 2)) Go a copier)"; exit 7 }
$null = robocopy $source $cible /MIR /IS /IT /IM /COPY:DAT /DCOPY:DAT /R:2 /W:2 /NFL /NDL /NJH /NJS /NP; if ($LASTEXITCODE -ge 8) { "ARRET : copie impossible (robocopy $LASTEXITCODE)"; exit 6 }
# controle : chaque fichier annonce par layout.json est la, avec la bonne taille
$contenu = (Get-Content -Raw -LiteralPath (Join-Path $cible "layout.json") | ConvertFrom-Json).content; $faux = 0
foreach ($f in $contenu) { $q = Join-Path $cible $f.path; if (-not (Test-Path -LiteralPath $q) -or (Get-Item -LiteralPath $q).Length -ne $f.size) { $faux++; "manque ou taille fausse : $($f.path)" } }
if ($faux) { "ECHEC : $faux fichiers a revoir"; exit 1 }
$version = ((Get-Content -Raw -LiteralPath (Join-Path $cible "manifest.json")) | ConvertFrom-Json).package_version
"INSTALLE : version $version, $(@($contenu).Count + 2) fichiers, $([math]::Round($taille / 1e9, 2)) Go"; "dans $cible"; exit 0
