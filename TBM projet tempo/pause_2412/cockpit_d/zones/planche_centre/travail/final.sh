#!/bin/bash
# final.sh : dernier passage complet de planche_centre, a lancer par outils/tour.sh (DUREE=1500, une seule place). 1. construit, cuit en 4096 et depose dans sortie/ ; 2. controle les fichiers deposes et tire cinq images dans travail/images.
Z="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre"; B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
"$B" -b --factory-startup -t 4 --python "$Z/src/construit.py" -- tout range grav controle sauve_haut cuire4096 sauve_bas < /dev/null > "$Z/travail/c9.log" 2>&1
"$B" -b --factory-startup -t 4 --python "$Z/src/fin.py" -- im=oeil,gmc,photoN,hs,log suf=_f ech=48 < /dev/null > "$Z/travail/f2.log" 2>&1
