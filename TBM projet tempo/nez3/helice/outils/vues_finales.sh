#!/bin/bash
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh" >/dev/null 2>&1
bash "$SP/nez3/b.sh" 290 --python "$W/nez3/helice/outils/vue_photo.py" -- "$W/nez3/helice/projet/TBM960_HELICE.blend" "$W/nez3/helice/vues/ph2/g_nv.json" > "$SP/nez3/helice/t/journal/vf1.txt" 2>&1; echo "nv $? $(date +%T)"
bash "$SP/nez3/b.sh" 200 --python "$W/nez3/helice/outils/vue_photo.py" -- "$W/nez3/helice/projet/TBM960_HELICE.blend" "$W/nez3/helice/vues/ph2/g_no.json" "$W/nez3/helice/projet/texture.CONE_NOIR" > "$SP/nez3/helice/t/journal/vf2.txt" 2>&1; echo "no $? $(date +%T)"
