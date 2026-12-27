# visite.ps1 -Dossier <ou> [-Pas 1.5] [-Minutes 25] : photographie la fenetre du jeu pendant que l'utilisateur se promene.
# Seulement quand Flight Simulator est la fenetre active ; seulement si l'image a change. Fin : creer FIN dans le dossier.
param([string]$Dossier, [double]$Pas = 1.5, [int]$Minutes = 25)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices;
public static class Fen { [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow(); [DllImport("user32.dll")] public static extern int GetWindowThreadProcessId(IntPtr h, out int p); [DllImport("user32.dll")] public static extern bool SetProcessDPIAware(); }
"@
[void][Fen]::SetProcessDPIAware(); New-Item -ItemType Directory -Force $Dossier | Out-Null
$fin = Join-Path $Dossier "FIN"; if (Test-Path $fin) { Remove-Item -LiteralPath $fin }
$enc = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object { $_.MimeType -eq "image/jpeg" }
$par = New-Object System.Drawing.Imaging.EncoderParameters 1; $par.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), 88L
$t0 = Get-Date; $n = 0; $avant = $null
"debut $(Get-Date -Format HH:mm:ss)"
while (((Get-Date) - $t0).TotalMinutes -lt $Minutes -and -not (Test-Path $fin)) {
  $p = 0; [void][Fen]::GetWindowThreadProcessId([Fen]::GetForegroundWindow(), [ref]$p); $jeu = Get-Process FlightSimulator2024 -ErrorAction SilentlyContinue
  if (-not $jeu) { "jeu ferme"; break }
  if ($p -eq $jeu.Id) {
    $b = New-Object System.Drawing.Bitmap 2560, 1440; $g = [System.Drawing.Graphics]::FromImage($b); $g.CopyFromScreen(0, 0, 0, 0, $b.Size); $g.Dispose()
    $m = New-Object System.Drawing.Bitmap $b, 32, 18; $v = for ($y = 1; $y -lt 18; $y++) { for ($x = 0; $x -lt 32; $x++) { $c = $m.GetPixel($x, $y); $c.R + $c.G + $c.B } }; $m.Dispose()
    $d = 999; if ($avant) { $d = 0; for ($i = 0; $i -lt $v.Count; $i++) { $d += [math]::Abs($v[$i] - $avant[$i]) }; $d = $d / $v.Count / 3 }
    if ($d -gt 2.5) { $n++; $b.Save((Join-Path $Dossier ("v{0:d4}_{1}.jpg" -f $n, (Get-Date -Format HHmmss))), $enc, $par); $avant = $v }
    $b.Dispose()
  }
  Start-Sleep -Milliseconds ([int]($Pas * 1000))
}
"fin $(Get-Date -Format HH:mm:ss) : $n images"
