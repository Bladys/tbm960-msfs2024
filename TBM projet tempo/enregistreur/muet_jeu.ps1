# Garde le jeu en sourdine pendant un essai, puis lui rend son reglage d'avant. Ne touche a aucun autre programme.
#   powershell -ExecutionPolicy Bypass -File muet_jeu.ps1            attend le jeu, coupe son son, tourne jusqu'a la fin du jeu ou jusqu'au fichier RENDS_LE_SON
# Fin propre : creer RENDS_LE_SON a cote de ce script (le son revient tout de suite), ou fermer le jeu (le son est rendu des que le jeu a commence a se fermer).
param([int]$MinutesMax = 90)
$ici = $PSScriptRoot; $rends = Join-Path $ici "RENDS_LE_SON"; if (Test-Path $rends) { Remove-Item -LiteralPath $rends }
$t0 = Get-Date; $dit = $false; $m = Join-Path $ici "Muet.exe"
function Jeu { Get-Process FlightSimulator2024 -ErrorAction SilentlyContinue | Sort-Object StartTime -Descending | Select-Object -First 1 }
"attente du jeu depuis $($t0.ToString('HH:mm:ss'))"
while (((Get-Date) - $t0).TotalMinutes -lt $MinutesMax) {
  if (Test-Path $rends) { $p = Jeu; if ($p) { & $m $p.Id 0 }; Remove-Item -LiteralPath $rends; "son rendu a $(Get-Date -Format HH:mm:ss)"; exit 0 }
  $p = Jeu
  if ($p) { $r = & $m $p.Id 1; if ($LASTEXITCODE -eq 0) { if (-not $dit) { "son coupe a $(Get-Date -Format HH:mm:ss) : $r"; $dit = $true } } }
  elseif ($dit) { "le jeu est ferme a $(Get-Date -Format HH:mm:ss) : verifier que le son a ete rendu avant"; exit 2 }
  Start-Sleep -Milliseconds 800
}
$p = Jeu; if ($p) { & $m $p.Id 0 }; "duree maximale : son rendu"; exit 1
