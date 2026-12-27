#!/bin/bash
# A lancer par le tour de role : DUREE=1500 bash outils/tour.sh bash chaine_haut.sh : resculpte la forme haute (haut.py) puis ecrit sortie/sieges_haut.blend et ses vues.
S="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges"; PY="/h/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe"; cd "$S/src" || exit 1; J="$S/travail/chaine_haut.log"
echo "== haut $(date +%H:%M:%S)" > "$J"; "$PY" -X utf8 haut.py >> "$J" 2>&1 || exit 2; echo "sculpture faite $(date +%H:%M:%S)" >> "$J"
