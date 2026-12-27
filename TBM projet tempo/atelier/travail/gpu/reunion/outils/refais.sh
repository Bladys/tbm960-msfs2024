# refais.sh <modules separes par des virgules> : reconstruit ces modules, l'ensemble brut et l'apercu des joints peints
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" gpu
( "$PY" "$CO/construire_tout.py" "$TR/reunion" places=3 seulement=1 modules=$1 && bl "$CO/construire.py" "$TR/reunion" brut pieces="$TR/reunion/modules" nom=ens0.blend ) 2>&1 | grep -a "^module\|total\|rror\|ECHEC\|enregistre\|sans piece" | cut -c1-150; bl "$TR/reunion/outils/lignes_apercu.py" "$TR/reunion/modules" "$TR/reunion/lignes.blend" | grep LIGNES
