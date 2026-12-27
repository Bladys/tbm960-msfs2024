#!/bin/bash
# Laisse passer sieges, planche_cotes et coque (ordre demande a 23 h 12), au plus tard jusqu'a l'heure donnee en premier argument, puis prend son tour dans la file.
Z="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones"; R="$Z/plafond/travail/repere_2312"; touch -t 202612242312 "$R"
while [ "$(date +%Y%m%d%H%M)" -lt "$1" ]; do
  n=0; for z in sieges planche_cotes coque; do [ -n "$(find "$Z/$z/travail/cuisson" "$Z/$z/sortie/texture" -maxdepth 1 -type f -newer "$R" 2>/dev/null | head -1)" ] && n=$((n+1)); done
  [ $n = 3 ] && break; sleep 20
done
echo "file prise a $(date +%H:%M:%S), zones deja passees : $n" > "$Z/plafond/travail/ordre.txt"
cd "$Z/plafond/src" && rm -rf __pycache__; shift
DUREE=1800 bash "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/outils/tour.sh" "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -t 4 --python construit.py -- "$@" < /dev/null > ../travail/construit.log 2>&1
date +%H:%M:%S; tail -4 ../travail/construit.log
