#!/bin/bash
# lance.sh script.py args... : Blender en tache de fond, par le tour de role
bash "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/outils/tour.sh" "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -t 4 --python "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src/$1" -- "${@:2}" < /dev/null 2>&1 | grep --line-buffered -v "^Fra:\|^Read blend\|^$\|Saved: '\|^Time:"
