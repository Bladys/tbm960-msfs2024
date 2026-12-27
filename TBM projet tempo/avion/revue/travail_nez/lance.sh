#!/bin/bash
# lance.sh <fichier de vues sans .py> [largeur] [echantillons] [secondes] : attend une place aussi longtemps qu'il faut
S="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; L="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; T="$S/avion/revue/travail_nez"
for k in 1 2 3 4 5 6 7 8; do
  bash "$S/nez3/b.sh" "${4:-420}" --python "$L/avion/revue/travail_nez/lot.py" -- "$L/avion/revue/projet" "$L/avion/revue/travail_nez" - "${2:-1600}" "${3:-48}" vues="$L/avion/revue/travail_nez/$1.py" > "$T/$1.log" 2>&1; r=$?
  [ $r = 9 ] || break
done
echo "code $r"; grep -c RENDU "$T/$1.log"; grep -i "error\|Traceback\|TEMPS" "$T/$1.log" | head; date
