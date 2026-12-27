#!/bin/bash
# lance.sh script.py journal [options] : Blender en tache de fond par le tourniquet
S="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d"; f="$1"; j="$2"; shift 2
bash "$S/outils/tour.sh" "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -t 4 --python "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src/$f" -- "$@" < /dev/null > "$S/zones/sieges/travail/$j" 2>&1
echo "fin $?" >> "$S/zones/sieges/travail/$j"
