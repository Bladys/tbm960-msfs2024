#!/bin/bash
# 28/12/2026 : porte -> reunion -> toute la lumiere (retours_copie6/lumiere/tout.sh). Ne pose rien dans l'avion. Reprise : tout.sh seul si la reunion est faite.
cd "/h/TBM 980/TBM 960/TBM projet tempo"; F=refonte/porte6/montage/fus; d() { echo "$1 $(date +%H:%M:%S)"; }; d debut
rm -f $F/modules/mod_porte_pilote.log; bash refonte/porte6/montage.sh porte_pilote 2>&1 | tail -3 | cut -c1-200; grep -q "^module porte_pilote" $F/modules/mod_porte_pilote.log || { d "ECHEC porte"; exit 1; }
rm -f $F/fus1.blend; bash refonte/porte6/reunion.sh > refonte/retours_copie8/controle/reunion.txt 2>&1; [ -s $F/fus1.blend ] || { d "ECHEC reunion"; tail -5 refonte/retours_copie8/controle/reunion.txt; exit 1; }; grep "RESULTAT" refonte/retours_copie8/controle/reunion.txt; grep "deroulee" refonte/porte6/montage/journaux/construit.txt; d reunion
bash refonte/retours_copie6/lumiere/tout.sh; d "CHAINE FINIE"
