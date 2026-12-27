#!/bin/bash
# repetition de la preparation de la copie 5 ; ne compile rien, n'installe rien
T="/h/TBM 980/TBM 960/TBM projet tempo"; cd "$T/cockpit_d/integration"; PY="$T/venv/Scripts/python.exe"; export TBM960_COPIE=final; W="H:/TBM 980/TBM 960/TBM projet tempo"; J=journaux
"$PY" -X utf8 -B "$W/refonte/avion/src/paquet.py" "$W/refonte/avion/projet" > $J/rep_paquet.txt 2>&1; echo "paquet code $? $(date +%H:%M:%S)"
"$PY" -X utf8 -B outils/prend_socle.py > $J/exporte.txt 2>&1; echo "socle code $? $(date +%H:%M:%S)"
SANS_EXPORT=1 bash outils/reprend.sh > $J/rep_reprend.txt 2>&1; echo "reprend code $? $(date +%H:%M:%S)"
