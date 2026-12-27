#!/bin/bash
# faire.sh <modules> : construit mes modules, les assemble avec la base (t/tout.blend)
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh" > /dev/null; H="$W/nez3/train_haut"; L="$SP/nez3/train_haut"
bash "$SP/nez3/b.sh" 400 --python "$H/src/construire_train.py" -- "$H/t" brut modules=$1 nom=lot_$2.blend > "$L/construire.log" 2>&1; grep -E "^module|Error|error|Traceback|assert|enregistre|FILE PLEINE|TEMPS" "$L/construire.log"
grep -q "enregistre" "$L/construire.log" || { tail -25 "$L/construire.log"; exit 1; }
B="$H/t/tout.blend"; [ -f "$L/t/tout.blend" ] || B="$H/t/base0.blend"
bash "$SP/nez3/b.sh" 200 --python "$H/ensemble.py" -- "$B" "$H/t/lot_$2.blend" "$H/t/tout.blend" 2>&1 | grep -E "ENSEMBLE|Error|error"
