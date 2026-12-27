#!/bin/bash
# suite.sh : export et percee du coin haut ; si rien ne perce, controles, cuisson, vues
cd "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail"; PY="/h/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe"
"$PY" -X utf8 -B exporte.py 2>&1 | tail -2 > suite.txt; "$PY" -X utf8 -B perce_hab.py | cut -c1-240 >> suite.txt
n=$(grep -A1 "^avant\|^droite\|^oeil" suite.txt | grep -c "traverse : 0 "); echo "yeux sans percee : $n sur 3" >> suite.txt; [ "$n" = 3 ] || exit 3
"$PY" -X utf8 -B courbure.py > courbure.txt 2>&1; "$PY" -X utf8 -B croise_1454.py planche_cotes planche_centre volants console plafond sieges > voisins_1454.txt 2>&1; bash fin_essai.sh calcul
