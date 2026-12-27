#!/bin/bash
# DUREE=5400 bash outils/tour.sh bash chaine_fin2.sh : normales du bout d'epaule, meme rangement, puis chaine_retouche.sh court et livraison.py
S="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d"; PY="/h/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe"; cd "$S/zones/sieges/src" || exit 1
"$PY" -X utf8 export_np.py > ../travail/export.log 2>&1 && "$PY" -X utf8 remet.py > ../travail/remet.log 2>&1 || exit 2
VUES0="epaule" bash chaine_retouche.sh court || exit 3
cd "$S/socle" && "/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --factory-startup -t 4 --python "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle/livraison.py" -- sieges < /dev/null > "$S/zones/sieges/travail/livraison.log" 2>&1
