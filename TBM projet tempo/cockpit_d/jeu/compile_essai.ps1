# Compile la copie d'essai du cockpit (cockpit_d\integration\projet\paquet) sous son propre nom, sans toucher au paquet livre.
#   clic droit, "Executer avec PowerShell"   ou   powershell -ExecutionPolicy Bypass -File compiler.ps1 [-Tout]
# Le simulateur doit etre ferme : l'outil le lance lui-meme, sans fenetre, le temps de la compilation (une a trois minutes).
# La compilation se fait dans une copie temporaire, car l'outil refuse les chemins qui contiennent des espaces. Les dates des fichiers sont gardees : l'identifiant de chaque animation en depend.
param([switch]$Tout, [string]$Sdk = "C:\MSFS 2024 SDK", [int]$MinutesMax = 25, [string]$Dossier = "H:\TBM 980\TBM 960\TBM projet tempo\cockpit_d\integration\projet\paquet", [string]$Nom = "rays-aircraft-tbm960-cockpit", [string]$Projet = "")
$ErrorActionPreference = "Stop"; $ici = $Dossier; if (-not $Projet) { $Projet = (Get-ChildItem -LiteralPath $ici -Filter *.xml -File | Select-Object -First 1).Name }; "projet $Projet, paquet $Nom"; $outil = Join-Path $Sdk "Tools\bin\fspackagetool.exe"
if (-not (Test-Path $outil)) { "ARRET : outil introuvable : $outil (donner le dossier du SDK avec -Sdk)"; exit 2 }
if (Get-Process FlightSimulator2024 -ErrorAction SilentlyContinue) { "ARRET : fermer d'abord le simulateur"; exit 3 }
$base = "D:\cache_et_journaux\compilation"; if (-not (Test-Path $base)) { $base = $env:TEMP }; if (-not $base -or $base -match "[ ~]") { $base = $env:PUBLIC }      # copie de travail, gardee pour aller plus vite la fois suivante ; on peut l'effacer
$racine = Join-Path $base "tbm960_compilation_essai"; if ($racine -match " ") { "ARRET : le dossier temporaire contient un espace : $racine"; exit 5 }
if ($Tout -and (Test-Path $racine)) { Remove-Item -LiteralPath $racine -Recurse -Force }
$null = New-Item -ItemType Directory -Force $racine; Copy-Item -LiteralPath (Join-Path $ici $Projet) -Destination $racine -Force
foreach ($d in "PackageDefinitions", "PackageSources") { $null = robocopy (Join-Path $ici $d) (Join-Path $racine $d) /MIR /COPY:DAT /DCOPY:DAT /NFL /NDL /NJH /NJS /NP; if ($LASTEXITCODE -ge 8) { "ARRET : copie de $d impossible"; exit 6 } }
$t0 = Get-Date; "compilation lancee a $($t0.ToString('HH:mm:ss'))"
$a = @("`"$racine\$Projet`"", "-nopause", "-outputtoseparateconsole", "-mirroring"); if ($Tout) { $a += "-rebuild" }
$null = Start-Process -FilePath $outil -ArgumentList $a -PassThru -WindowStyle Minimized; $vu = $false
while (((Get-Date) - $t0).TotalMinutes -lt $MinutesMax) {
  $p = Get-Process FlightSimulator2024 -ErrorAction SilentlyContinue
  if ($p) { $vu = $true } elseif ($vu) { break } elseif (((Get-Date) - $t0).TotalSeconds -gt 150) { "ARRET : le simulateur n'a pas demarre en 150 s. Si une fenetre Xbox attend une connexion, la terminer puis relancer."; exit 4 }
  Start-Sleep -Milliseconds 700
}
Start-Sleep -Seconds 2; $sortie = Join-Path $racine "Packages\$nom"; $rapport = Join-Path $racine "_PackageInt\_RPTErrors.xml"
$bon = $true; foreach ($f in "manifest.json", "layout.json") { $q = Join-Path $sortie $f; if (-not (Test-Path $q) -or (Get-Item $q).LastWriteTime -lt $t0) { $bon = $false; "manque : $f" } }
if ((Test-Path $rapport) -and -not ((Get-Content -Raw $rapport).Trim().EndsWith("<RPTErrors/>"))) { $bon = $false; "erreurs du constructeur :"; Get-Content $rapport | Select-Object -First 40 }
if (-not $bon) { "ECHEC de la compilation. Details : $env:LOCALAPPDATA\Packages\Microsoft.Limitless_8wekyb3d8bbwe\LocalCache\BuilderLogError.txt"; exit 1 }
$null = robocopy $sortie (Join-Path $ici "Packages\$nom") /MIR /COPY:DAT /DCOPY:DAT /NFL /NDL /NJH /NJS /NP; if ($LASTEXITCODE -ge 8) { "ARRET : copie du paquet impossible"; exit 6 }
"REUSSI en $([int]((Get-Date) - $t0).TotalSeconds) s : $(Join-Path $ici "Packages\$nom")"; exit 0
