# meme controle sur les modules de la version 0.7.0, pour comparer
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/atelier/env.sh" aile
J="refonte/ailes/journaux/sens_avant.log"; : > "$J"
for m in $1; do echo "=== $m" >> "$J"; LIMITE=300 bl "$PWD/refonte/ailes/outils/sens.py" "H:/TBM 980/TBM 960/TBM projet tempo/refonte/atelier/travail/aile/modules/mod_$m.blend" >> "$J" 2>&1; done; echo "FIN $(date +%H:%M:%S)" >> "$J"
cd "/h/TBM 980/TBM 960"
