# suite.sh : plusieurs rendus l'un apres l'autre ; chaque ligne de l'entree : nom puis arguments de rendu.py
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh"; M="$W/nez3/capot_dehors"
while read -r nom reste; do [ -z "$nom" ] && continue; bash "$SP/nez3/b.sh" 200 --python "$M/rendu.py" -- "$M/t/moteur0.blend" "$M/vues/$nom.png" $reste 2>&1 | grep -E "RENDU|Error|error" | sed 's/.*vues/vues/'; done
