#!/bin/bash
# avec le capot et le moteur : joindre puis collisions du module verin (durites neuves)
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh" > /dev/null; H="$W/nez3/train_haut"; L="$SP/nez3/train_haut"
bash "$SP/nez3/b.sh" 200 --python "$H/src/joindre.py" -- "$H/t/avec_capot.blend" "$H/t/tout_e.blend" "$W/nez2/travail_m/moteur1.blend" 2>&1 | tail -3 > "$L/capot.log"
bash "$SP/nez3/b.sh" 500 --python "$H/src/collisions_train.py" -- "$H/t/avec_capot.blend" module=verin min=.04 etats=tout capot=1 fixes=1 2>&1 | grep -E "CONTACT|RESULTAT|Error|FILE" >> "$L/capot.log"; date >> "$L/capot.log"
