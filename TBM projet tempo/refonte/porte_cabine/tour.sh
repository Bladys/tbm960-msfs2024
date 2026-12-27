# rend les photos calees et les vues demandees d'un essai complet : bash tour.sh <prefixe> <vues> [photos] [passes]
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refonte/env.sh"
P=$1; V=$2; PH=$3; N=${4:-24}; D="$R/porte_cabine"; B="$R/essais/porte_cabine/projet/TBM960_FUSELAGE.blend"; X="contexte=$J/TBM960_FUSELAGE.blend"
if [ -n "$V" ]; then LIMITE=2400 bl "$D/vues.py" "$B" "$D/images/$P" vues=$V large_img=1300 passes=$N "$X" remplace=porte_cabine,karman,escalier expo=${EXPO:-1} > "$D/tour_vues.log" 2>&1; fi
if [ -n "$PH" ]; then LIMITE=2400 bl "$R/outils/regarde.py" "$B" "$D/images/${P}x.png" photos=$PH passes=$N "$X" remplace=porte_cabine,karman,escalier > "$D/tour_photos.log" 2>&1; for v in $(echo $PH | tr , ' '); do mv -f "$D/images/r_$v.png" "$D/images/${P}r_$v.png" 2>/dev/null; done; fi
echo fini $(date +%H:%M:%S)
