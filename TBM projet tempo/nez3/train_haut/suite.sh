#!/bin/bash
# suite.sh <modules> <suffixe> <dossier de vues> <vues> : construit, puis rend les vues
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh" > /dev/null; H="$W/nez3/train_haut"; L="$SP/nez3/train_haut"
bash "$L/faire.sh" $1 $2 || exit 1
mkdir -p "$L/vues/$3"; bash "$SP/nez3/b.sh" 280 --python "$H/src/voir_train.py" -- "$H/t/tout.blend" "$H/vues/$3" photos=$4 ech=32 2>&1 | grep -iE "Saved|Error"; date
