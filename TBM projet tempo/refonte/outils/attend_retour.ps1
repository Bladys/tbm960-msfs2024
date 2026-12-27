# Attend que quelqu'un touche le clavier ou la souris (seule chose lue : depuis combien de temps rien n'a bouge), puis s'arrete. Sert a demander l'acces a l'ecran au bon moment, sans reveiller personne.
param([int]$HeuresMax = 9)
Add-Type @'
using System; using System.Runtime.InteropServices;
public static class Inactif { [StructLayout(LayoutKind.Sequential)] struct L { public uint cb; public uint t; } [DllImport("user32.dll")] static extern bool GetLastInputInfo(ref L l); public static double Minutes() { L l = new L(); l.cb = 8; GetLastInputInfo(ref l); return unchecked((uint)Environment.TickCount - l.t) / 60000.0; } }
'@
$t0 = Get-Date; $n = 0
while (((Get-Date) - $t0).TotalHours -lt $HeuresMax) {
  if ([Inactif]::Minutes() -lt 0.5) { $n++ } else { $n = 0 }
  if ($n -ge 3) { "activite au clavier ou a la souris a $(Get-Date -Format HH:mm:ss)"; exit 0 }      # trois lectures de suite : pas un simple tremblement de la souris
  Start-Sleep -Seconds 15
}
"personne en $HeuresMax h"; exit 1
