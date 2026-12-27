#!/bin/bash
# fin_essai.sh : export, controles, cuisson (un second passage si Blender tombe), quatre vues ; s'arrete si la cuisson manque
cd "/h/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail"; PY="/h/TBM 980/TBM 960/TBM projet tempo/venv/Scripts/python.exe"
"$PY" -X utf8 -B exporte.py 2>&1 | tail -2 > fin_essai.txt; { "$PY" -X utf8 -B croise_coin.py | grep -v "GAU\|PIEDS"; "$PY" -X utf8 -B croise_angles.py; "$PY" -X utf8 -B perce_hab.py | cut -c1-300; "$PY" -X utf8 -B couture.py; "$PY" -X utf8 -B trous_porte.py; "$PY" -X utf8 -B croise.py planche_cotes planche_centre volants console plafond sieges; "$PY" -X utf8 -B dos.py | grep -v "capot\|bloc_av" | awk '/==/||$1>4'; } >> fin_essai.txt 2>&1
[ "$1" = cuire ] || true; [ "$1" = calcul ] && { date >> fin_essai.txt; exit 0; }
for k in 1 2; do rm -f essai/texture/CKP_COQUE_NORM.png; echo 'textures.py -- uv cuire final essai' > tache.txt; bash tache.sh; [ -f essai/texture/CKP_COQUE_NORM.png ] && break; echo "cuisson manquee, passage $k" >> fin_essai.txt; done
[ -f essai/texture/CKP_COQUE_NORM.png ] || exit 1
printf 'coin_porte.py -- neuf ech=48 w=1440 jour\ncoin_porte.py -- neuf ech=48 w=1440 essai jour\ncoin_porte.py -- neuf ech=48 w=1440 essai jour rasant\n' > tache.txt; bash tache.sh
