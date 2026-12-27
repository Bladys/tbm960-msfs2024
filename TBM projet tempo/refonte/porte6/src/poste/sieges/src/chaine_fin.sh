#!/bin/bash
# A lancer par le tour de role apres chaine_tout.sh : DUREE=2400 bash outils/tour.sh bash chaine_fin.sh [vues|voisins|haut ...]
# Autres vues du siege final, essai de toutes les positions contre les autres zones, forme haute resculptee.
S="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges"; PY="/h/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe"; cd "$S/src" || exit 1; J="$S/travail/chaine_fin.log"
B() { f="$1"; j="$2"; shift 2; "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -t 4 --python "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src/$f" -- "$@" < /dev/null > "$S/travail/$j" 2>&1; echo "$f fin $? $(date +%H:%M:%S)" >> "$J"; }
echo "== $* $(date +%H:%M:%S)" > "$J"
for k in ${*:-vues voisins haut}; do
  case $k in
    vues) PRE="${PRE:-v4}" ECH="${ECH:-48}" PX="${PX:-1200}" B monte.py vues.log final ${VUES:-boucle masque epaule entier casque} ;;
    voisins) B voisins.py voisins.log ;;
    haut) "$PY" -X utf8 haut.py > "$S/travail/haut.log" 2>&1 && echo "sculpture faite $(date +%H:%M:%S)" >> "$J"; PRE=haut ECH=40 PX=1200 B monte_haut.py monte_haut.log avant epaule ;;
  esac
done
