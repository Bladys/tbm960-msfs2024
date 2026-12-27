# Protege le PC pendant un essai dans le jeu : aucun calcul de Blender de mes equipes ne doit tourner en meme temps (le 24/12 les deux ensemble ont fige le PC).
#   powershell -ExecutionPolicy Bypass -File garde_jeu.ps1 pause      cree PAUSE_JEU, laisse 5 min aux Blender en cours pour finir, endort aussitot tout Blender lance apres ; tourne jusqu'a la disparition de PAUSE_JEU
#   powershell -ExecutionPolicy Bypass -File garde_jeu.ps1 reprend    enleve PAUSE_JEU et reveille tout ce qui dort encore (a lancer aussi si le garde a ete coupe)
#   powershell -ExecutionPolicy Bypass -File garde_jeu.ps1 regule -Places 6   laisse tout le monde travailler, mais au plus N Blender sans fenetre eveilles a la fois (les plus anciens d'abord), les autres dorment en attendant leur tour
#        N se change en marche dans refonte\PLACES_BLENDER.txt ; moins de 1,5 Go de memoire libre : un calcul de moins, plus de 2,5 Go pendant 15 s : un de plus ; un depart toutes les 8 s (refonte\DEPART) ; le jeu ouvert : jamais plus de 2. S'arrete quand refonte\FIN_REGULE apparait.
# Ne touche jamais au Blender du joueur (celui qui a une fenetre, lance sans --background).
param([string]$Mode = "pause", [int]$MinutesMax = 60, [int]$MinutesFin = 5, [int]$Places = 6)
$T = Split-Path (Split-Path $PSScriptRoot); $signal = Join-Path $T "refonte\PAUSE_JEU"; $liste = Join-Path $T "refonte\essais\garde_jeu_endormis.txt"
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class Sommeil {
  [DllImport("ntdll.dll")] static extern int NtSuspendProcess(IntPtr h);
  [DllImport("ntdll.dll")] static extern int NtResumeProcess(IntPtr h);
  [DllImport("kernel32.dll")] static extern IntPtr OpenProcess(uint a, bool i, int p);
  [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);
  public static bool Dors(int p) { IntPtr h = OpenProcess(0x0800, false, p); if (h == IntPtr.Zero) return false; int r = NtSuspendProcess(h); CloseHandle(h); return r == 0; }
  [DllImport("psapi.dll")] static extern bool EmptyWorkingSet(IntPtr h);
  public static bool Allege(int p) { IntPtr h = OpenProcess(0x0500, false, p); if (h == IntPtr.Zero) return false; bool r = EmptyWorkingSet(h); CloseHandle(h); return r; }      // rend la memoire vive d'un calcul endormi (il la reprend au reveil)
  public static bool Reveille(int p) { IntPtr h = OpenProcess(0x0800, false, p); if (h == IntPtr.Zero) return false; int r = NtResumeProcess(h); CloseHandle(h); return r == 0; }
}
'@
function Blenders { Get-CimInstance Win32_Process -Filter "Name='blender.exe'" | Where-Object { $_.CommandLine -match '--background' } }      # seuls les Blender sans fenetre des equipes
function Reveille-Tout {
  if (Test-Path $liste) { foreach ($l in Get-Content $liste) { $q = $l -split ';'; $p = Get-Process -Id $q[0] -ErrorAction SilentlyContinue; if ($p -and $p.ProcessName -eq 'blender' -and "$($p.StartTime.Ticks)" -eq $q[1]) { $r = [Sommeil]::Reveille([int]$q[0]); "reveille $($q[0]) : $r" } }; Remove-Item -LiteralPath $liste }
}
if ($Mode -eq "reprend") { if (Test-Path $signal) { Remove-Item -LiteralPath $signal }; Start-Sleep -Seconds 1; Reveille-Tout; "les equipes repartent, $(Get-Date -Format HH:mm:ss)"; exit 0 }
if ($Mode -eq "regule") {
  $fp = Join-Path $T "refonte\PLACES_BLENDER.txt"; $fin = Join-Path $T "refonte\FIN_REGULE"; if (Test-Path $fin) { Remove-Item -LiteralPath $fin }; Set-Content -LiteralPath $fp -Value $Places -Encoding ASCII
  Reveille-Tout; $genre = @{}; $dort = @{}; $passe = 0; $att = Join-Path $T "refonte\ATTENTE"; $affiche = ""; $mem = 99; $dernier = ""; $lim = 2; $calme = 0; $dep = Join-Path $T "refonte\DEPART"; $fj = Join-Path $T "refonte\JEU"; $jd = $null; $py = @{}; $cp = Join-Path $T "cockpit_d\outils\PAUSE"; $pl = Join-Path $T "cockpit_d\outils\places"; $ouvre = Get-Date; "regulation des calculs depuis $(Get-Date -Format HH:mm:ss), $Places a la fois"
  while (-not (Test-Path $fin)) {
    $n = $Places; try { $n = [int](Get-Content -LiteralPath $fp -TotalCount 1 -ErrorAction Stop) } catch {}
    if ($passe % 8 -eq 0) { $mem = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB; $jeu = [bool](Get-Process FlightSimulator2024 -ErrorAction SilentlyContinue)
      if ($jeu -ne $jd) { try { [IO.File]::WriteAllText($fj, "$([int]$jeu)`n"); $jd = $jeu } catch {} }      # lu par cockpit_d/outils/tour.sh
      # scripts Python des equipes : meme priorite que les Blender, et six coeurs au plus chacun (le 25/12 a 9 h, un seul en prenait huit et tous les Blender attendaient). Ceux des autres logiciels ne sont pas touches.
      foreach ($p in @(Get-Process python -ErrorAction SilentlyContinue)) { try { $k = "$($p.Id);$($p.StartTime.Ticks)" } catch { continue }; if ($py[$k]) { continue }; $c = "$((Get-CimInstance Win32_Process -Filter "ProcessId=$($p.Id)" -ErrorAction SilentlyContinue).CommandLine)"; if (-not $c) { continue }; $py[$k] = 1
        if ($c -match 'projet tempo|scratchpad|-X utf8' -and $c -notmatch 'mcp') { try { $p.PriorityClass = "BelowNormal"; $p.ProcessorAffinity = [IntPtr][int64](63 -shl (2 * ($p.Id % 6))) } catch {} } }
      foreach ($p in @(Get-Process blender -ErrorAction SilentlyContinue)) { try { if ("$($p.PriorityClass)" -eq 'Idle') { $p.PriorityClass = "BelowNormal" } } catch {} }      # file du cockpit lancee avec l'ancien nice
      # file du cockpit : sans place libre, PAUSE (marque « regulateur ») fait taire les boucles d'attente ; elle s'ouvre des qu'une place existe, et 8 s par minute de toute facon. Une PAUSE posee par quelqu'un d'autre n'est jamais retiree.
      $np = if ($mem -lt 1.5) { 0 } elseif ($mem -lt 4.5) { 1 } elseif ($jeu) { 2 } elseif ($mem -ge 10) { 4 } else { 3 }; $pris = @(Get-ChildItem -LiteralPath $pl -Directory -Filter 'p*' -ErrorAction SilentlyContinue | Where-Object { [int]$_.Name.Substring(1) -le $np }).Count
      $s = ((Get-Date) - $ouvre).TotalSeconds; if ($s -gt 60) { $ouvre = Get-Date; $s = 0 }
      if ($pris -lt $np -or $s -lt 8) { if ((Test-Path -LiteralPath $cp) -and "$(Get-Content -LiteralPath $cp -TotalCount 1 -ErrorAction SilentlyContinue)" -eq 'regulateur') { Remove-Item -LiteralPath $cp -ErrorAction SilentlyContinue } }
      elseif (-not (Test-Path -LiteralPath $cp)) { try { [IO.File]::WriteAllText($cp, "regulateur`n") } catch {} }
      if ($mem -lt 0.8) { $lim = 1; $calme = 0 } elseif ($mem -lt 1.5) { $lim = [math]::Max(2, $lim - 1); $calme = 0 } elseif ($mem -gt 2.5) { $calme++; if ($calme -ge 3 -or $mem -gt 6) { $lim = [math]::Min($n, $lim + 1); $calme = 0 } }      # un cran a la fois, selon la memoire
      $d = Get-Item -LiteralPath $dep -ErrorAction SilentlyContinue; if ($d -and ((Get-Date) - $d.CreationTime).TotalSeconds -gt 8 -and $mem -gt 2) { Remove-Item -LiteralPath $dep -ErrorAction SilentlyContinue } }; $passe++      # un seul depart toutes les 8 s
    if ($jeu -and $n -gt 2) { $n = 2 }; $n = [math]::Min($n, $lim)
    $L = foreach ($p in @(Get-Process blender -ErrorAction SilentlyContinue)) {
      try { $k = "$($p.Id);$($p.StartTime.Ticks)" } catch { continue }
      if (-not $genre[$k]) { $c = (Get-CimInstance Win32_Process -Filter "ProcessId=$($p.Id)" -ErrorAction SilentlyContinue).CommandLine; if (-not $c) { continue }; $genre[$k] = if ($c -match '--background') { "equipe" } else { "joueur" }; if ($genre[$k] -eq "equipe") { try { $p.PriorityClass = "BelowNormal" } catch {} } }
      if ($genre[$k] -eq "equipe") { [pscustomobject]@{ Id = $p.Id; Cle = $k; Debut = $p.StartTime } }
    }
    $L = @($L | Sort-Object Debut); $change = $false
    for ($i = 0; $i -lt $L.Count; $i++) {
      $k = $L[$i].Cle
      if ($i -lt $n) { if ($dort[$k]) { if ([Sommeil]::Reveille($L[$i].Id)) { $dort.Remove($k); $change = $true } } }
      elseif (-not $dort[$k]) { if ([Sommeil]::Dors($L[$i].Id)) { [void][Sommeil]::Allege($L[$i].Id); $dort[$k] = 1; $change = $true } }
    }
    foreach ($k in @($dort.Keys)) { if ($k -notin $L.Cle) { $dort.Remove($k); $change = $true } }
    $q = if ($L.Count -ge $n) { "1" } else { "0" }; if ($q -ne $affiche) { try { [IO.File]::WriteAllText($att, "$q`n"); $affiche = $q } catch {} }      # lu par bl, B et construire_tout avant de lancer un Blender de plus
    if ($change) { if ($dort.Count) { Set-Content -LiteralPath $liste -Value @($dort.Keys) -Encoding ASCII } elseif (Test-Path $liste) { Remove-Item -LiteralPath $liste } }
    $e = "$([math]::Min($n, $L.Count)) en calcul, $($dort.Count) en attente"; if ($passe % 60 -eq 1 -and $e -ne $dernier) { "$(Get-Date -Format HH:mm:ss) : $e, $([math]::Round($mem, 1)) Go libres"; $dernier = $e }
    Start-Sleep -Milliseconds 600
  }
  Remove-Item -LiteralPath $fin; if ("$(Get-Content -LiteralPath $cp -TotalCount 1 -ErrorAction SilentlyContinue)" -eq 'regulateur') { Remove-Item -LiteralPath $cp }; if (Test-Path $att) { Remove-Item -LiteralPath $att }; Reveille-Tout; "fin de la regulation a $(Get-Date -Format HH:mm:ss)"; exit 0
}
$t0 = Get-Date; Set-Content -LiteralPath $signal -Value "essai dans le jeu depuis $($t0.ToString('HH:mm:ss'))" -Encoding ASCII
"pause demandee a $($t0.ToString('HH:mm:ss'))"
# les calculs deja en cours ont $MinutesFin minutes pour finir ; tout Blender sans fenetre lance apres (sans passer par bl) est endormi aussitot
$vus = @{}; if (Test-Path $liste) { Get-Content $liste | ForEach-Object { $vus[$_] = "dort" } }
$premier = $true; $libre = $false
while ((Test-Path $signal) -and ((Get-Date) - $t0).TotalMinutes -lt $MinutesMax) {
  $enCours = 0; $tard = ((Get-Date) - $t0).TotalMinutes -ge $MinutesFin
  foreach ($p in @(Get-Process blender -ErrorAction SilentlyContinue)) {
    $k = "$($p.Id);$($p.StartTime.Ticks)"
    if (-not $vus[$k]) {
      $c = (Get-CimInstance Win32_Process -Filter "ProcessId=$($p.Id)" -ErrorAction SilentlyContinue).CommandLine
      if ($c -notmatch '--background') { $vus[$k] = if ($c) { "joueur" } else { $null }; continue }
      $vus[$k] = if ($premier) { "ancien" } else { "nouveau" }
    }
    if ($vus[$k] -eq "nouveau" -or ($vus[$k] -eq "ancien" -and $tard)) { $r = [Sommeil]::Dors($p.Id); Add-Content -LiteralPath $liste -Value $k -Encoding ASCII; "endormi $($p.Id) ($($vus[$k])) a $(Get-Date -Format HH:mm:ss) : $r"; $vus[$k] = "dort" }
    if ($vus[$k] -eq "ancien") { $enCours++ }
  }
  $premier = $false
  if (-not $libre -and $enCours -eq 0) { $libre = $true; "PLACE LIBRE a $(Get-Date -Format HH:mm:ss)" }
  Start-Sleep -Milliseconds 500
}
if (Test-Path $signal) { Remove-Item -LiteralPath $signal; "duree maximale atteinte : pause levee" }
Reveille-Tout; "fin du garde a $(Get-Date -Format HH:mm:ss)"
