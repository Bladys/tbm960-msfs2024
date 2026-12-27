#!/bin/bash
# tests.sh <suffixe> : contacts de mes modules dans tous les etats, puis avec le capot et la cloison
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh" > /dev/null; H="$W/nez3/haut2"; L="$SP/nez3/haut2"; s=$1; T="$H/t/tout.blend"
for m in verin direction trappes soute; do bash "$SP/nez3/b.sh" 400 --python "$H/src/collisions_train.py" -- "$T" module=$m min=.03 etats=tout > "$L/coll_${m}_$s.log" 2>&1 & done; wait
bash "$SP/nez3/b.sh" 120 --python "$H/src/joindre.py" -- "$H/t/joint_$s.blend" "$T" "$W/nez3/reuni/t/moteur0.blend" > "$L/joindre_$s.log" 2>&1
bash "$SP/nez3/b.sh" 500 --python "$H/src/collisions_train.py" -- "$H/t/joint_$s.blend" capot=1 min=.03 etats=tout > "$L/coll_capot_$s.log" 2>&1
echo FINI
