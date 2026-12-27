#!/bin/bash
# recuit puis images, dans une seule place de la file
cd "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/src"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
"$B" -b --factory-startup -t 4 --python recuit.py < /dev/null > ../travail/recuit.log 2>&1; grep -q "RECUIT FINI" ../travail/recuit.log || exit 1
"$B" -b --factory-startup -t 4 --python vues_finales.py -- bouche tete panneau disj < /dev/null > ../travail/vues.log 2>&1
