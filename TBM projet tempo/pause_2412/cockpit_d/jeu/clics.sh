#!/bin/bash
# clics.sh NOM duree ["pose x y z tx ty tz fov"] : enregistre toutes les variables du poste pendant qu'on clique (et tient la camera a la pose donnee)
cd "/h/TBM 980/TBM 960/TBM projet tempo/enregistreur" || exit 1
mapfile -t V < ../cockpit_d/jeu/variables.txt
if [ -n "$3" ]; then echo "$3" > camera.txt; (nohup timeout $(($2 + 4)) ./Camera.exe suit camera.txt > ../cockpit_d/jeu/$1_camera.txt 2>&1 &); fi
(nohup timeout $(($2 + 20)) ./Suivi.exe ../cockpit_d/jeu/$1.csv $2 "${V[@]}" > ../cockpit_d/jeu/$1.txt 2>&1 &)
sleep 2; echo "enregistre : $1"
