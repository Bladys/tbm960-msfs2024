#!/bin/bash
# final.sh : dernier passage complet de planche_centre, a lancer par outils/tour.sh (DUREE=5400, une seule place). 1. construit, cuit en 4096 et depose dans sortie/ ; 2. controle les fichiers deposes et tire six images dans travail/images.
Z="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
date "+debut %d/%m %H:%M:%S" > "$Z/travail/final.log"; mkdir -p "$Z/travail/sources_cuites"; cp -p "$Z/src/"*.py "$Z/travail/sources_cuites/"
"$B" -b --factory-startup -t 4 --python "$Z/src/construit.py" -- tout range grav controle sauve_haut cuire4096 sauve_bas < /dev/null > "$Z/travail/c9.log" 2>&1; date "+cuit %d/%m %H:%M:%S (code $?)" >> "$Z/travail/final.log"
"$B" -b --factory-startup -t 4 --python "$Z/src/fin.py" -- im=oeil,gmc,photoN,hs,log,md suf=_f ech=48 < /dev/null > "$Z/travail/f2.log" 2>&1; date "+fini %d/%m %H:%M:%S (code $?)" >> "$Z/travail/final.log"
