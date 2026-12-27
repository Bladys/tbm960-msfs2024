#!/bin/bash
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh" >/dev/null 2>&1
J="$SP/nez3/helice/t/journal"
for k in 1 2 3; do bash "$SP/nez3/b.sh" 200 --python "$W/nez3/helice/outils/voir_meca.py" -- "$W/nez3/helice/t/etape1.blend" "$W/nez3/helice/vues/m_fin" croise > "$J/croise_fin.txt" 2>&1; grep -q "FILE PLEINE" "$J/croise_fin.txt" || break; done; echo "croise $(date +%T)"
