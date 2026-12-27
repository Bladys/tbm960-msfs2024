#!/bin/bash
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"; Z="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes"
bash "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/outils/tour.sh" bash -c '"$0" -b --factory-startup -t 4 --python-exit-code 1 --python "$1/travail/retouche.py" < /dev/null && "$0" -b --factory-startup -t 4 --python-exit-code 1 --python "$1/src/cuit.py" -- taille=4096 sans_cuisson livre controle allume=sol images=droite ech=48 < /dev/null' "$B" "$Z" 2>&1 | grep --line-buffered -v "^Fra:\|^$\|Saved: '\|^Time:"
