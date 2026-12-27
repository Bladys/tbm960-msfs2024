# un tour complet, un seul Blender a la fois : bash tour.sh <nom> <modules> <vues : options de vues_cabine.py...>
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
N=$1; MODS=$2; shift 2; Z="$RP/cabine_parois"; J="$Z/travail/tour_$N.log"; E="$R/essais/cabine_parois"; SA="$R/cabine_parois/arbre/src/fuselage"
bash "$Z/outils/essai.sh" cabine_parois "$MODS" C ${TAILLE:-1024} ${ETAPES:-dc} > "$J" 2>&1 || { echo "ARRET essai" >> "$J"; exit 1; }
grep -q "decor hors\|Traceback\|Error" "$RP/essais/cabine_parois/journaux/construit.log" && { tail -12 "$RP/essais/cabine_parois/journaux/construit.log" >> "$J"; echo "ARRET construction" >> "$J"; exit 1; }
bl "$R/cabine_parois/outils/compte.py" "$E/fus1.blend" cabine_parois,vitrage 2>&1 | grep COMPTE >> "$J"
for m in cabine_parois vitrage; do bl "$SA/controle_fus.py" "$E/fus1.blend" $m 2>&1 | grep -E "DEFAUT|module|RESULTAT" >> "$J"; done
if [ $# -gt 0 ]; then LIMITE=1700 bl "$R/cabine_parois/outils/vues_cabine.py" "${BLEND:-$E/fus1.blend}" "$R/cabine_parois/images/$N.png" passes=24 expo=.5 "lampes=0,31,-185,14;0,31,-215,14;0,31,-245,14" "contexte=$R/essais/base/projet/TBM960_FUSELAGE.blend" "remplace=$MODS" "$@" 2>&1 | grep -E "image|Error|Traceback" >> "$J"; fi
echo "TOUR FINI $(date +%H:%M:%S)" >> "$J"
