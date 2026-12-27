# controles_fin.sh : cran de ralenti, alarme de survitesse, atterrissage leger ; avion au sol au depart
cd "/h/TBM 980/TBM 960/TBM projet tempo/enregistreur"; PID=${1:-91236}; M="GENERAL ENG THROTTLE LEVER POSITION:1;percent"
echo "== cran de ralenti (au sol)"; ./Suivi.exe cran.csv 9 "$M" "PROP BETA:1;degrees" "PROP THRUST:1;pounds" "SIM ON GROUND;Bool" a:0.5 "V:$M=-4" a:4 "V:$M=-14" a:7 "V:$M=0" | tr -d '\r' | tail -1
../venv/Scripts/python.exe - <<'PY'
import csv
R = list(csv.reader(open("cran.csv", encoding="utf-8"), delimiter=";"))[1:]
for t in (.3, .7, 1.2, 1.8, 2.5, 3.5, 4.3, 5, 6, 6.8, 7.5, 8.8): r = min(R, key=lambda r: abs(float(r[0]) - t)); print("   t %.1f : manette %s %%, poussee %s lb, au sol %s" % (t, r[1], r[3], r[4]))
PY
echo "== survitesse"; (./Ecoute.exe $PID ../sons/ecoute/survitesse_8e.wav 16 > /dev/null 2>&1) & sleep 1; timeout 14 ./Fige.exe air 16.22 -61.60 6000 165 ${VS:-290} 2>&1 | tr -d '\r' | tail -1 | cut -c1-140 & sleep 5; ./Var.exe lire "AIRSPEED INDICATED;knots" "OVERSPEED WARNING;Bool" "STALL WARNING;Bool" | tr -d '\r'; sleep 8; ./Fige.exe libre 2>&1 | tr -d '\r' | tail -1; wait; date +%H:%M:%S
