#!/bin/bash
# apres.sh <commande...> : attend que plus aucune zone n'attende ni n'occupe une place dans la file (trois lectures de suite), puis passe par tour.sh. Une seule demande du socle a la fois.
T="/h/TBM 980/TBM 960/TBM projet tempo"; k=0; t0=$SECONDS
autres() { powershell.exe -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='bash.exe'\" | Where-Object { \$_.CommandLine -match 'outils/tour\.sh' -and \$_.CommandLine -notmatch 'cockpit_d/socle|shell-snapshots' } | ForEach-Object { \$_.ProcessId }" 2>/dev/null | tr -d '\r'; }
while [ $k -lt 3 ]; do
  if [ -e "$T/refonte/PAUSE_JEU" ] || [ -e "$T/cockpit_d/outils/PAUSE" ] || [ -n "$(autres)" ]; then k=0; else k=$((k+1)); fi
  [ $((SECONDS - t0)) -gt "${PATIENCE:-5400}" ] && { echo "patience finie, passage par la file"; break; }
  [ $k -lt 3 ] && sleep 60
done
echo "place demandee apres $((SECONDS - t0)) s d'attente"; exec bash "$T/cockpit_d/outils/tour.sh" "$@"
