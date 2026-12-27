#!/bin/bash
# controle_issue.sh <projet> <nom> : course de l'issue de secours, contacts et profondeurs
cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh >/dev/null 2>&1; T0="H:/TBM 980/TBM 960/TBM projet tempo"; cd "$T0"; J="refonte/porte6/img/c6b"; N="$2"
timeout 60 venv/Scripts/python.exe -X utf8 -B refonte/porte6/ouvre.py "$1" ISSUE_SECOURS "$J/$N.npz"
LIMITE=100 bl "$T0/refonte/porte6/ouvre.py" "$T0/$J/$N.npz" > "$J/${N}_a.txt" 2>&1 &
LIMITE=100 bl "$T0/refonte/porte6/ouvre_prof.py" "$T0/$J/$N.npz" > "$J/${N}_p.txt" 2>&1 &
wait; grep "^t " "$J/${N}_p.txt" | cut -c1-420; echo; grep " x " "$J/${N}_a.txt" | cut -c1-230 | head -24; grep -h Error "$J/${N}_a.txt" "$J/${N}_p.txt"
