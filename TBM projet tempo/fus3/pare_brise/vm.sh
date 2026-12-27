#!/bin/bash
# plusieurs vues libres en un seul chargement : bash vm.sh <fichier.blend> "nom;cx,cy,ca;dx,dy,da;large;focale|..." [taille=..] [ech=..] [gris=1]
. "/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/essai_env.sh" > /dev/null 2>&1
F=$1; V=$2; shift; shift; timeout 560 "$B52" $O --python "$W/fus3/pare_brise/voir_moi.py" -- "$F" "$W/fus3/pare_brise/vues" "v=$V" "$@" < /dev/null 2>&1 | grep -E "Error|Traceback|RENDU|line" | tail -20
