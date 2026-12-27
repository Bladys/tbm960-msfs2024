#!/bin/bash
# ombres_tout.sh <projet/> <prefixe complet> : les 36 vues, un processus a la fois, reprend ou il s'est arrete ; puis suspects, marches et silhouettes. ESSAI=... : cartes d'essai (prefixe neuf)
cd "/h/TBM 980/TBM 960/TBM projet tempo"; export LIBRE_MO=900 ENGAGE_MO=2500 OPENBLAS_NUM_THREADS=2
for i in 0 1 2 3 4 5; do for e in 1 2; do nice -n 15 timeout 400 venv/Scripts/python.exe -X utf8 -B refonte/porte6/ombres.py "$1" "$2" $i/6 2>&1 | tail -7; [ -s "$2_$i.json" ] && break; done; done
venv/Scripts/python.exe -X utf8 refonte/porte6/ombres_bilan.py "$2" 40
nice -n 15 venv/Scripts/python.exe -X utf8 -B refonte/porte6/ombres.py marches "$2"
