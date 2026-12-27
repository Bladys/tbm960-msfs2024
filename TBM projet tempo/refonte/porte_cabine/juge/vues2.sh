. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
D="$R/porte_cabine/juge"; DP="$RP/porte_cabine/juge"
LIMITE=2400 bl "$D/vues2.py" "$D/essai/projet/TBM960_FUSELAGE.blend" "$D/images/" passes=28 "contexte=$J/TBM960_FUSELAGE.blend" remplace=porte_cabine,karman,escalier > "$DP/v3.log" 2>&1; echo "V3 $(date +%H:%M:%S)"
