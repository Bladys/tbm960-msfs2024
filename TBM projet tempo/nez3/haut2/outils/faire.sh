#!/bin/bash
# faire.sh <modules> <suffixe> : construit mes modules et les assemble avec la base (t/tout.blend)
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh" > /dev/null; H="$W/nez3/haut2"; L="$SP/nez3/haut2"
bash "$SP/nez3/b.sh" 400 --python "$H/src/construire_train.py" -- "$H/t" brut modules=$1 nom=lot_$2.blend > "$L/construire_$2.log" 2>&1; grep -E "^module|Error|error|Traceback|assert|enregistre|FILE PLEINE|TEMPS" "$L/construire_$2.log"
grep -q "enregistre" "$L/construire_$2.log" || { tail -25 "$L/construire_$2.log"; exit 1; }
B="$H/t/tout.blend"; [ -f "$L/t/tout.blend" ] || B="$W/nez4/tt/train0.blend"
bash "$SP/nez3/b.sh" 200 --python "$H/outils/ensemble.py" -- "$B" "$H/t/lot_$2.blend" "$H/t/tout.blend" 2>&1 | grep -E "ENSEMBLE|Error|error"
