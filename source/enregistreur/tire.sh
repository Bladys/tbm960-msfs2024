#!/bin/bash
# tire.sh [options] : essai court, puissance puis lacher, et ce que fait le cap
cd "/h/TBM 980/TBM 960/TBM projet tempo/enregistreur" || exit 1
./Essais.exe tire essais_jeu lat=16.26821 lon=-61.54755 cap=100.84 p1=187 p2=187 p3=47 p4=47 p5=169 p6=169 carb=1000 chauffe=6 "$@" 2>&1 | tail -1 | tr -d '\r'
F=$(ls -t essais_jeu/tire_Rays*.csv | head -1); nice -n 10 timeout 40 ../venv/Scripts/python.exe -X utf8 -B tranche.py "$F" 13 24 .7 vsol,cap,palonnier,roue_av,r,roulis,beta,ay,couple_pct,traction,c0,c1,c2 | head -${L:-18}
