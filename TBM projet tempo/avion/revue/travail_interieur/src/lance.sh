#!/bin/bash
# lance.sh <fichier.json> <largeur> <ech> [extra]   : relance tant que la file est pleine
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_interieur"
for k in 1 2 3; do
  bash "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/b.sh" 420 --python "$T/src/mult.py" -- "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/projet" "$T" - $2 $3 vues="$T/src/$1" $4 > "$T/src/$1.log" 2>&1
  r=$?; [ $r != 9 ] && break
done
grep -v "^Fra:\|^Saved\|^ Time" "$T/src/$1.log" | grep "RENDU\|QUOI\|VUE\|Error\|error\|INVENT\|TEMPS\|FILE\|Traceback\|line" | tail -60; date
