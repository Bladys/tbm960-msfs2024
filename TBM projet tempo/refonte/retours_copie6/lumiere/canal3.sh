#!/bin/bash
# canal3.sh nom "ox,oy,oz" "tx,ty,tz" champ [dossiers d'essai...] : ombre enregistree vue du meme endroit, copie 6 puis chaque essai -> vues/<nom>_<essai>_ao.png
cd "/h/TBM 980/TBM 960/TBM projet tempo"; L=refonte/retours_copie6/lumiere; n=$1; o=$2; t=$3; c=$4; shift 4
f() { ESSAI="$2" nice -n 15 venv/Scripts/python.exe -X utf8 -B refonte/porte6/canaux.py $L/vues/${n}_$1 "($o)" "($t)" $c > $L/journaux/canal_${n}_$1.txt 2>&1 || tail -3 $L/journaux/canal_${n}_$1.txt; rm -f $L/vues/${n}_$1_{id.npz,nor.png,inv.png}; }
f copie6 ""
for d in "$@"; do e=; for x in $L/essai/$d/*_COMP.png; do e="$e;$(basename $x)=$x"; done; f $d "${e#;}"; done
