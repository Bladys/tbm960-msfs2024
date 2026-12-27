#!/bin/bash
# A lancer par le tour de role (chapitre 3 du cahier) : DUREE=1800 bash outils/tour.sh bash chaine.sh range
# chaine.sh [depuis] : range, peint, occulte et compose les cartes 4K des sieges. depuis : range | peint | ombre | compose
S="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges"; PY="/h/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe"; cd "$S/src" || exit 1; J="$S/travail/chaine.log"; d="${1:-range}"
echo "== depuis $d $(date +%H:%M:%S)" > "$J"
if [ "$d" = range ]; then "$PY" -X utf8 construire.py >> "$J" 2>&1 || exit 2; "$PY" -X utf8 textes.py >> "$J" 2>&1; "$PY" -X utf8 mouvements.py > "$S/travail/mouvements.log" 2>&1; "$PY" -X utf8 verifie_ilots.py >> "$J" 2>&1; echo "rangement fait $(date +%H:%M:%S)" >> "$J"; fi
if [ "$d" = range ] || [ "$d" = peint ]; then "$PY" -X utf8 peinture.py >> "$J" 2>&1 || exit 3; echo "peinture faite $(date +%H:%M:%S)" >> "$J"; fi
if [ "$d" != compose ]; then "$PY" -X utf8 occlusion.py >> "$J" 2>&1 || exit 4; "$PY" -X utf8 occlusion.py reunit >> "$J" 2>&1 || exit 4; fi
"$PY" -X utf8 compose.py >> "$J" 2>&1 || exit 5; echo "fin $(date +%H:%M:%S)" >> "$J"
