#!/bin/bash
# ombres_essai.sh <essai> : mesure des 36 vues avec les cartes d'essai/<essai> (copie6 : cartes du projet)
cd "/h/TBM 980/TBM 960/TBM projet tempo"; L=refonte/retours_copie6/lumiere; W="H:/TBM 980/TBM 960/TBM projet tempo"; e=; [ "$1" = copie6 ] || for x in $L/essai/$1/*_COMP.png; do e="$e;$(basename $x)=$W/$x"; done; export ESSAI="${e#;}"; bash refonte/porte6/ombres_tout.sh "$W/cockpit_d/integration/final/projet/" "$W/$L/ombres/$1" > $L/journaux/ombres_$1.txt 2>&1; echo "fini $1 $(date +%H:%M)"
