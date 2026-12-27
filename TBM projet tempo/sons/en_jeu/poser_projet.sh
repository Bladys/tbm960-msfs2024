#!/bin/bash
# pose sons/en_jeu/sound.xml dans la copie construite du projet ouvert dans l'editeur ("origine" remet celui d'origine)
cd "/h/TBM 980/TBM 960/TBM projet tempo"
D="/c/Users/Rays/AppData/Local/Temp/tbm960_compilation/Packages/rays-aircraft-tbm960-nez/SimObjects/Airplanes/Rays_TBM960_Nez/common/sound/sound.xml"
S=sons/en_jeu/sound.xml; [ "$1" = origine ] && S=sons/en_jeu/sound_compile_origine.xml
[ "$(stat -c %s "$S")" = 18969 ] || { echo "taille refusee"; exit 1; }
cp "$S" "$D"; echo "projet : $(stat -c '%s octets, %y' "$D")"
