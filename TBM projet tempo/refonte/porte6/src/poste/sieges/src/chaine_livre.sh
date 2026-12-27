#!/bin/bash
# Par le tour de role : DUREE=5400 bash outils/tour.sh bash chaine_livre.sh : assemblage sur les cartes deja faites (controle, sortie), puis chaine_fin.sh (vues, voisins, forme haute).
S="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges"; cd "$S/src" || exit 1; export PRE=v4 ECH=48 PX=1200
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -t 4 --python "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src/monte.py" -- controle sortie final chauffe < /dev/null > "$S/travail/v4.log" 2>&1; r=$?; echo "fin $r $(date +%H:%M:%S)" >> "$S/travail/v4.log"; [ $r = 0 ] || exit $r
bash chaine_fin.sh vues voisins haut
