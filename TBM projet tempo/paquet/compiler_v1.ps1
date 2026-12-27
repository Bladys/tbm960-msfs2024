param([string]$Projet, [string]$Paquet, [int]$MinutesMax = 25, [switch]$Tout)
$outil = "C:\MSFS 2024 SDK\Tools\bin\fspackagetool.exe"
$log = "$env:LOCALAPPDATA\Packages\Microsoft.Limitless_8wekyb3d8bbwe\LocalCache\BuilderLogError.txt"
if (Get-Process FlightSimulator2024 -ErrorAction SilentlyContinue) { "ARRET : le simulateur tourne deja, je ne lance rien"; exit 3 }
$avant = 0; if (Test-Path $log) { $avant = (Get-Item $log).Length }
$t0 = Get-Date; "depart $($t0.ToString('HH:mm:ss'))"
$a = @("`"$Projet`"", "-nopause", "-outputtoseparateconsole"); if ($Tout) { $a += "-rebuild" }
$null = Start-Process -FilePath $outil -ArgumentList $a -PassThru -WindowStyle Minimized
$vu = $false
while (((Get-Date) - $t0).TotalMinutes -lt $MinutesMax) {
  $p = Get-Process FlightSimulator2024 -ErrorAction SilentlyContinue
  if ($p) { if (-not $vu) { $vu = $true; "constructeur demarre $((Get-Date).ToString('HH:mm:ss'))" } }
  elseif ($vu) { break }
  elseif (((Get-Date) - $t0).TotalSeconds -gt 150) { "ARRET : le simulateur n'a pas demarre en 150 s (fenetre Xbox en attente ?)"; Get-Process | Where-Object { $_.ProcessName -match 'gamelaunch|gamingservices(tc)?ui' } | Select-Object ProcessName, Id, StartTime | Format-Table -AutoSize; exit 4 }
  Start-Sleep -Milliseconds 700
}
Start-Sleep -Seconds 2
"fin $((Get-Date).ToString('HH:mm:ss')), duree $([int]((Get-Date) - $t0).TotalSeconds) s"
$n = 0; if (Test-Path $log) { $n = (Get-Item $log).Length }
if ($n -ne $avant) {
  $f = [System.IO.File]::Open($log, 'Open', 'Read', 'ReadWrite'); if ($n -gt $avant) { $null = $f.Seek($avant, 'Begin') }
  $r = New-Object System.IO.StreamReader($f); $txt = $r.ReadToEnd(); $r.Close()
  "== messages du constructeur"; [regex]::Matches($txt, '(?s)Builder/[^\r\n]*\r?\n\{\r?\n(.*?)\r?\n\}') | ForEach-Object { $_.Value } | Where-Object { $_ -match [regex]::Escape($Paquet) } | ForEach-Object { $_ -replace '\r?\n', ' ' } | Select-Object -Unique
} else { "== aucun nouveau message d'erreur" }
$rac = Split-Path $Projet; $sortie = Join-Path $rac "Packages\$Paquet"
foreach ($x in "manifest.json", "layout.json") { "$x : $(Test-Path (Join-Path $sortie $x))" }
