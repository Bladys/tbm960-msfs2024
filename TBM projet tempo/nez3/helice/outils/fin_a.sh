#!/bin/bash
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh" >/dev/null 2>&1
J="$SP/nez3/helice/t/journal"
for k in 1 2 3; do bash "$SP/nez3/b.sh" 280 --python "$W/nez3/helice/outils/rendre_helice.py" -- "$W/nez3/helice/projet" "$W/nez3/helice/vues/pres_apres" 01,03,04,05,07,08 1200 48 > "$J/pres_ap.txt" 2>&1; grep -q "FILE PLEINE" "$J/pres_ap.txt" || break; done; echo "vues $(date +%T)"
