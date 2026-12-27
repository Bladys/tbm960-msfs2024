#!/bin/bash
# garde.sh <morceau de ligne de commande> <journal> : arrete MON calcul Blender (reconnu a sa ligne de commande) si le simulateur s'ouvre ; s'arrete seul quand le fichier <journal>.fin apparait
while [ ! -e "$2.fin" ]; do
  if tasklist | grep -qi flightsim; then powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"Name='blender.exe'\" | Where-Object { \$_.CommandLine -like '*$1*' } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force }"; echo "ARRET : simulateur ouvert $(date +%H:%M:%S)" >> "$2"; break; fi
  sleep 10
done
