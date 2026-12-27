# un tour complet en un seul Blender : bash refonte/sieges/tour.sh <definition> <etapes curpfvk> <prefixe> <vues,separees>        suivi : refonte/essais/sieges_b/journaux/tour.log, finit par TOUR FINI
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; export W PY_PROJET="$PY" LIMITE=14000 ATLAS=$1
"$PY" -X utf8 -B "$SF/dessiner_fus.py" "$R/essais/sieges_b" sieges > "$RP/essais/sieges_b/journaux/dessine.log" 2>&1
F=$("$PY" -X utf8 -B refonte/sieges/tour.py "$@" | tr -d '\r'); bl "$R/sieges/enchaine.py" "$F" > "$RP/essais/sieges_b/journaux/tour.log" 2>&1; echo "sorti $(date +%H:%M:%S)" >> "$RP/essais/sieges_b/journaux/tour.log"
