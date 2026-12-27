#!/bin/bash
# controles.sh : export puis tous les controles sans Blender ; resultat dans controles.txt
cd "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail"; PY="/h/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe"
{ [ "$1" = garde ] || "$PY" -X utf8 -B exporte.py 2>&1 | grep -a "coin \|affinage\|rror\|miroir\|ecrit"
"$PY" -X utf8 -B trous.py | grep -A2 "=="; "$PY" -X utf8 -B dos.py | grep -v "capot\|bloc_av" | awk '/==/||$1>4'
"$PY" -X utf8 -B croise.py ext; "$PY" -X utf8 -B croise.py planche_cotes planche_centre volants console plafond sieges; "$PY" -X utf8 -B croise_porte.py; date; } > controles.neuf 2>&1; mv controles.neuf controles.txt
