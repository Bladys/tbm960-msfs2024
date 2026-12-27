#!/bin/bash
# lance.sh <liste sans .json> : attend une place, reessaie tant que la file est pleine
W=/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad; T=$W/avion/revue/travail_droite_queue; X=C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue
for i in 1 2 3 4 5 6 7 8; do
  bash "$W/nez3/b.sh" 580 --python "$X/multi.py" -- "$X/$1.json" > $T/$1.log 2>&1; r=$?; [ $r = 9 ] || break
done
echo "FIN $1 code $r"; grep -c RENDU $T/$1.log; date
