#!/bin/bash
# vues.sh <av|ap> <seconde manette> <seconde volets> vues...   (0 = REV, 3.333 = MAX)
export LIBRE_MO=900 ENGAGE_MO=2500; cd "/h/TBM 980/TBM 960/TBM projet tempo"; B="H:/TBM 980/TBM 960/TBM projet tempo/"; q=$1; m=$2; v=$3; shift 3; [ $q = ap ] && P="${B}refonte/retours_copie6/console/essai2/projet/" || P="${B}cockpit_d/integration/final/projet/"
nice -n 15 venv/Scripts/python.exe -X utf8 -B refonte/porte6/vue_ciel.py "$P" "${B}refonte/retours_copie6/console/repare/$q" anim=CON_001:$m@COCKPIT anim=CON_001_TOILE:$m@COCKPIT anim=CON_002:$m@COCKPIT anim=CON_005:$v@COCKPIT anim=CON_005_TRANSLATION:$v@COCKPIT "$@"
