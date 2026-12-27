#!/bin/bash
# essayer.sh <reglages.json> : reprend les 3 cfg d'origine du paquet compile (0.5.0), applique les reglages, puis les depose dans la copie de compilation
# que le mode developpeur du jeu surveille : il propose alors de recharger (cliquer Oui), sans relancer le jeu.
cd "/h/TBM 980/TBM 960/TBM projet tempo" || exit 1
S="/h/TBM 980/TBM 960/paquet/Packages/rays-aircraft-tbm960-nez/SimObjects/Airplanes/Rays_TBM960_Nez/common/config"
C="/c/Users/Rays/AppData/Local/Temp/tbm960_compilation/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/common/config"
for f in flight_model engines systems; do cp "$S/$f.cfg" vol/en_jeu/config/$f.cfg || exit 2; done
venv/Scripts/python.exe -X utf8 -B vol/applique.py vol/en_jeu/config "$1" || exit 3
for f in flight_model engines systems; do cmp -s vol/en_jeu/config/$f.cfg "$C/$f.cfg" || { cat vol/en_jeu/config/$f.cfg > "$C/$f.neuf" && mv "$C/$f.neuf" "$C/$f.cfg" && echo "depose : $f.cfg"; }; done
