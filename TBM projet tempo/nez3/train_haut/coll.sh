#!/bin/bash
# coll.sh <fichier> <modules separes par des espaces> <journal>
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh" > /dev/null; : > "$SP/nez3/train_haut/$3"
for m in $2; do echo "== $m" >> "$SP/nez3/train_haut/$3"; bash "$SP/nez3/b.sh" 400 --python "$W/nez3/train_haut/src/collisions_train.py" -- "$W/nez3/train_haut/t/$1" module=$m min=.04 etats=tout 2>&1 | grep -E "CONTACT|RESULTAT|Error|FILE" >> "$SP/nez3/train_haut/$3"; done; date >> "$SP/nez3/train_haut/$3"
