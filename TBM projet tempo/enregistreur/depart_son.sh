# depart_son.sh <nom> : coupe le moteur, le laisse s'arreter, redemarre au demarreur ; note les variables image par image et enregistre le son du jeu seul
cd "/h/TBM 980/TBM 960/TBM projet tempo/enregistreur"; N=$1; D=${DUREE:-80}; PID=$(tasklist //FI "IMAGENAME eq FlightSimulator2024.exe" //FO CSV //NH | head -1 | cut -d'"' -f4)
(timeout $((D + 12)) ./Ecoute.exe $PID ../sons/ecoute/$N.wav $D > /dev/null 2>&1) &
DUREE=$D bash allumage_mesure.sh sons_$N.csv "CAMERA STATE;Enum" "L:1:TBM960_DEPART;number" "ENG TORQUE:1;foot pounds" a:0.5 "K:ENGINE_AUTO_SHUTDOWN=0" a:19.8 "K:TURBINE_IGNITION_SWITCH_SET1=1" a:20 "K:STARTER1_SET=1" | tail -1 | cut -c1-120; wait
nice -n 10 ../venv/Scripts/python.exe -X utf8 ../essai_2312/lit_allumage.py sons_$N.csv; date +%H:%M:%S
