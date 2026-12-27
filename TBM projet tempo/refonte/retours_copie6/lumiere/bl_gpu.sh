#!/bin/bash
# bl_gpu.sh <journal> <script.py> arguments... : un Blender par la file du PC ET par le jeton de la carte graphique ; refuse de partir si le simulateur tourne. LIMITE=1500 (secondes). Rend 0 si le journal ne contient pas d'erreur.
R="/h/TBM 980/TBM 960/TBM projet tempo"
if [ "$1" = interne ]; then shift; cd "$R"; . refonte/env.sh > /dev/null; bl "$@"; exit 0; fi
J="$1"; shift; tasklist | grep -qi flightsim && { echo "simulateur ouvert : aucune cuisson"; exit 9; }
GPU=1 DUREE=$(( ${LIMITE:-1500} + 60 )) bash "$R/cockpit_d/outils/tour.sh" bash "$R/refonte/retours_copie6/lumiere/bl_gpu.sh" interne "$@" > "$J" 2>&1
! grep -q "Traceback\|out of memory\|Error: Python\|AssertionError" "$J"
