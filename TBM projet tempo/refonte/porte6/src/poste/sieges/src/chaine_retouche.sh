#!/bin/bash
# Par le tour de role : DUREE=7200 bash outils/tour.sh bash chaine_retouche.sh : apres remet.py, repeint les ilots changes, refait leurs ombres, compose, assemble, controle ; puis vues, voisins et forme haute.
S="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges"; PY="/h/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe"; cd "$S/src" || exit 1; J="$S/travail/retouche.log"; date +%H:%M:%S > "$J"; export PRE=v5 ECH=48 PX=1200
"$PY" -X utf8 peinture.py retouche >> "$J" 2>&1 || exit 3; "$PY" -X utf8 occlusion.py 2 9 >> "$J" 2>&1 && "$PY" -X utf8 occlusion.py reunit >> "$J" 2>&1 || exit 4; "$PY" -X utf8 compose.py >> "$J" 2>&1 || exit 5; date +%H:%M:%S >> "$J"
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -t 4 --python "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src/monte.py" -- controle sortie final ${VUES0:-epaule arriere} < /dev/null > "$S/travail/v5.log" 2>&1; r=$?; echo "assemblage fin $r $(date +%H:%M:%S)" >> "$J"; [ $r = 0 ] || exit $r
[ "$1" = court ] || VUES="entier avant" bash chaine_fin.sh vues voisins haut; date +%H:%M:%S >> "$J"
