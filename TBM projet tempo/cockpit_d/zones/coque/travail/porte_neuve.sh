#!/bin/bash
# porte_neuve.sh : relit la porte du moment, refait les controles du coin contre elle, et la vue rasante
cd "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail"; PY="/h/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe"
bash tache.sh; cp porte_coin.npz porte_coin_1250.npz; cp porte_fermee.npz porte_coin.npz
{ "$PY" -X utf8 -B croise_angles.py; "$PY" -X utf8 -B trous_porte.py; "$PY" -X utf8 -B perce_hab.py | cut -c1-260; } > porte_neuve.txt 2>&1
