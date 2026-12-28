#!/bin/bash
# 28/12/2026 : porte pilote refaite d'apres F-HAHF -> reunion, inventaire, ombres (C parois, P porte, T echelle), peinture, finition, export. Ne pose rien dans l'avion (suite3.sh ensuite).
cd "/h/TBM 980/TBM 960/TBM projet tempo"; S=refonte/porte6; d() { echo "$1 $(date +%H:%M:%S)"; }
if [ "$1" != cuit ]; then rm -f $S/montage/fus/fus1.blend; R=$S/reunion.sh; [ "$1" = sansvues ] && R=refonte/retours_copie8/reunion_sans_vues.sh; bash $R | grep -v "^module" | tail -40; [ -s $S/montage/fus/fus1.blend ] || { d "ECHEC reunion"; exit 1; }
( . refonte/env.sh >/dev/null; LIMITE=300 bl "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/montage/semis6.py" ) > $S/montage/journaux/semis6.txt 2>&1; d "inventaire $(grep -c ^PIECE $S/montage/journaux/semis6.txt)"; fi
[ "$1" = reunion ] && exit 0
for l in C P T; do ( bash $S/cuissons.sh $l || echo "ECHEC $l" ) & done; wait
for l in C G S T D P; do [ -s $S/montage/fus/faits/cuit_$l ] || { d "manque $l"; exit 1; }; done; d cuissons
for e in 1.5 1.6 1.7 1.8; do bash refonte/outils/assemblage.sh base=refonte/porte6/montage lettres=CGSTDP $e > $S/montage/journaux/etape_$e.txt 2>&1; c=$?; grep -E "^(ok|ECHEC|arret|A VOIR)" $S/montage/journaux/etape_$e.txt | cut -c1-240; d "etape $e code $c"; [ $c = 0 ] || [ $e = 1.8 ] || exit 1; done; d "SUITE FINIE"
