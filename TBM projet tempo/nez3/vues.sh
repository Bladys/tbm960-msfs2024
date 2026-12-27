#!/bin/bash
# Le modele vu par les cameras calees de la video, puis planche photo | modele.
# usage : bash vues.sh <dossier src> <moteur0.blend> <dossier de sortie> <images separees par des virgules> [sans=DEBUTS,DE,NOMS] [ouvre=0|1] [k=1.2]
# images : 846 854 865 873 874 876 877 906 934 ; sortie : m_NNN.png (modele), c_NNN.jpg (photo a gauche ou au-dessus, modele a droite ou au-dessous). Porte gauche ouverte avec son tirant ; ouvre=0 et sans=PORTE_G,VIS_PORTE_G,TIRANT_G,TIGE_G,FERRURE_TIRANT_G pour l'enlever.
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh" > /dev/null 2>&1
S=$1; F=$2; D=$3; I=$4; shift 4; mkdir -p "$D"
bash "$SP/nez3/b.sh" 500 --python "$W/nez3/rendre9.py" -- "$F" "$W/compartiment/cams9.json" "$D" "$I" 40 "src=$S" k=1.2 "$@" 2>&1 | grep -E "Error|Traceback|FILE PLEINE|TEMPS" | tail -5
for i in ${I//,/ }; do "$PY" -X utf8 "$W/nez3/cote.py" "$D" $i 900; done
