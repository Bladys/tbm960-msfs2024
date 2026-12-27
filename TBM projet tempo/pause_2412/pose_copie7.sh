#!/bin/bash
# sauvegarde des projets avant la pose de la copie 7, puis pose (rien n'est compile ni installe)
cd "/h/TBM 980/TBM 960/TBM projet tempo" || exit 1; A="H:/TBM 980/TBM 960/TBM projet tempo"; S="$A/refonte/porte6/avant_montage/pose_copie7"; mkdir -p "$S"
sauve() { MSYS_NO_PATHCONV=1 robocopy "$A/$1" "$S/$2" /E /XJ /MT:8 /R:1 /W:1 /NFL /NDL /NJH /NP > "$S/$2.txt"; c=$?; [ $c -lt 8 ] && echo "sauve $2 (code $c)" || { echo "ECHEC sauvegarde $2 code $c"; exit 1; }; }
[ -d "$S/source" ] && [ -d "$S/final" ] || { sauve refonte/avion/projet source; sauve cockpit_d/integration/final/projet final; }; sauve cockpit_d/integration/travail/jeu jeu
bash refonte/retours_copie6/lumiere/tout.sh pose 2>&1
