#!/bin/bash
# lance.sh <nom du lot> [arguments en plus] : attend une place, relance si la file est pleine
S=/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad
TT="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_gauche"
L=$1; shift
for i in 1 2 3 4 5 6; do
  bash $S/nez3/b.sh 330 --python "$TT/lot.py" -- "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/projet" "$TT" - 1600 40 lot="$TT/$L.json" "$@" > "$TT/$L.log" 2>&1
  r=$?; [ $r = 9 ] || break
done
grep -a "RENDU\|QUOI\|VUE\|Error\|DEPASSE\|FILE" "$TT/$L.log" | tail -60; echo "fin $L code $r"; date
