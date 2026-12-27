#!/bin/bash
# reunion finale, ombres des parois et de la porte pilote, peinture, finition, export, controle (base : refonte/porte6/montage)
cd "/h/TBM 980/TBM 960/TBM projet tempo"; S=refonte/porte6; bash $S/reunion.sh | grep -v "^DEFAUT\|^module" || exit 1; [ -s $S/montage/fus/fus1.blend ] || exit 1
( bash $S/cuissons.sh C || echo "ECHEC C" ) & ( bash $S/cuissons.sh P || echo "ECHEC P" ) & wait
for l in C G S T D P; do [ -s $S/montage/fus/faits/cuit_$l ] || { echo "manque $l"; exit 1; }; done
for e in 1.5 1.6 1.7 1.8; do bash refonte/outils/assemblage.sh base=refonte/porte6/montage lettres=CGSTDP $e > $S/montage/journaux/etape_$e.txt 2>&1; c=$?; grep -E "^(ok|ECHEC|arret|A VOIR)" $S/montage/journaux/etape_$e.txt | cut -c1-240; echo "etape $e code $c $(date +%H:%M)"; [ $c = 0 ] || [ $e = 1.8 ] || exit 1; done
