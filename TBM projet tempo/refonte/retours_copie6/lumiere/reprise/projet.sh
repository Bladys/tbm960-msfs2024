#!/bin/bash
# projet.sh <essai> : copie du projet par liens physiques, cartes de l'essai a la place des COMP (le lien est retire avant la copie)
cd "/h/TBM 980/TBM 960/TBM projet tempo"; L=refonte/retours_copie6/lumiere; d=$L/projet_$1; mkdir -p $d/model $d/texture; cp -ln cockpit_d/integration/final/projet/model/* $d/model/ 2>/dev/null; cp -ln cockpit_d/integration/final/projet/texture/* $d/texture/ 2>/dev/null
for f in $L/essai/$1/*_COMP.png; do b=$(basename $f); rm -f $d/texture/$b; cp $f $d/texture/$b; done; ls $d/texture | wc -l
