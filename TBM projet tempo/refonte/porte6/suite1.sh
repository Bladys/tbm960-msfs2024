#!/bin/bash
# reunion, planche des parois, relief des cuirs, peinture de l'interieur (sauf la porte pilote, lettre P)
cd "/h/TBM 980/TBM 960/TBM projet tempo"; bash refonte/porte6/reunion.sh || exit 1; bash refonte/porte6/cuissons.sh C || exit 1
bash refonte/outils/assemblage.sh base=refonte/porte6/montage lettres=CGSTD 1.5 | grep -v "^ *decor" | tail -25 | cut -c1-260; date +%H:%M
