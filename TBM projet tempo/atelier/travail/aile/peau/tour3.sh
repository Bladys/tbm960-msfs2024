. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/env.sh" aile
bl "$TR/peau/croise.py" "$TR/peau/ens.blend" volet+aileron 2>&1 | grep -v "^Blender" > "$TR/peau/croise_va.txt"; tail -1 "$TR/peau/croise_va.txt"
bl "$TR/peau/croise.py" "$TR/peau/ens.blend" train 2>&1 | grep -v "^Blender" > "$TR/peau/croise_tr.txt"; tail -1 "$TR/peau/croise_tr.txt"
date
