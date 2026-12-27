#!/bin/bash
# Essai des matieres, par le tour de role : DUREE=2400 bash outils/tour.sh bash chaine_essai.sh [range|peint] ilots...
# Range (si demande) puis peint seulement les ilots nommes dans travail/peint_*.npy ; n'ecrit rien dans sortie/.
S="/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/sieges"; PY="/h/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe"; cd "$S/src" || exit 1; J="$S/travail/chaine_essai.log"; d="$1"; shift
echo "== $d $* $(date +%H:%M:%S)" > "$J"
if [ "$d" = range ]; then "$PY" -X utf8 construire.py >> "$J" 2>&1 || exit 2; "$PY" -X utf8 verifie_ilots.py >> "$J" 2>&1; echo "rangement fait $(date +%H:%M:%S)" >> "$J"; fi
"$PY" -X utf8 peinture.py "$@" >> "$J" 2>&1 || exit 3; echo "fin $(date +%H:%M:%S)" >> "$J"
