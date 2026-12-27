# construit un seul module dans le dossier d'essai, puis compte ses triangles. usage : bash refonte/ailes/outils/module.sh <module> [dossier d'essai]
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"; . "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/atelier/env.sh" aile
export LIMITE="${LIMITE:-900}"; T0="H:/TBM 980/TBM 960/TBM projet tempo"; D="$T0/refonte/essais/${2:-ailes}"; J="$T0/refonte/ailes/journaux/mod_$1.log"
bl "$CO/construire.py" "$D" "module=$1" "dans=$D/modules" > "$J" 2>&1; echo "construit $? $(date +%H:%M:%S)" >> "$J"
bl "$T0/refonte/ailes/outils/compte.py" "$D/modules/mod_$1.blend" "$T0/refonte/ailes/mesures/compte_$1.json" >> "$J" 2>&1; echo "FIN $? $(date +%H:%M:%S)" >> "$J"
