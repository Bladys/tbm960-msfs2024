#!/bin/bash
# ciel.sh <copie6|essai> [anim=...] vues... : vues a la lumiere du ciel, cartes de la copie 6 ou d'un essai -> vues/ciel_<essai>/
cd "/h/TBM 980/TBM 960/TBM projet tempo"; T="H:/TBM 980/TBM 960/TBM projet tempo"; L=refonte/retours_copie6/lumiere; e=$1; shift; export LIBRE_MO=900 ENGAGE_MO=2500; [ $e = copie6 ] && D="$T/cockpit_d/integration/final/projet/" || D="$T/$L/projet_$e/"; mkdir -p $L/vues/ciel_$e; nice -n 15 venv/Scripts/python.exe -X utf8 -B refonte/porte6/vue_ciel.py "$D" "$T/$L/vues/ciel_$e" "$@"
