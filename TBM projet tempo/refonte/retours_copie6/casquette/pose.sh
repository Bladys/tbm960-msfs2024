#!/bin/bash
# pose.sh : sauvegarde puis pose la casquette neuve dans la zone coque (maille, trois cartes) et declare le grain CASQUETTE. Ni cuisson, ni export. Relancable : part toujours des fichiers EN PLACE (blend et cartes), ne remplace que COQ_CASQUETTE et ses zones ; verifie : repeindre deux fois ne change rien.
cd "/h/TBM 980/TBM 960/TBM projet tempo" || exit 1; . refonte/env.sh; D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/casquette"; Q="cockpit_d/zones/coque/sortie"; V="refonte/porte6/avant_montage/retours6_casquette"; PV="nice -n 15 venv/Scripts/python.exe -X utf8 -B"
if [ ! -e "$V/fait" ]; then mkdir -p "$V/texture" && cp -p $Q/coque_bas.blend "$V/" && cp -p $Q/texture/CKP_COQUE_{ALBD,COMP,NORM}.png "$V/texture/" && cp -p refonte/commun/details/details.json cockpit_d/socle/grains.py cockpit_d/zones/coque/travail/monte_tex.py "$V/" && touch "$V/fait" || exit 2; fi
( cd "$D" && nice -n 15 ../../../venv/Scripts/python.exe -X utf8 -B habille.py "H:/TBM 980/TBM 960/TBM projet tempo/$Q/texture/" ) > "$D/hab.log" 2>&1 || { echo "ARRET habille"; exit 3; }
cp -p "$D/grain/TBM960_DETAIL_CASQUETTE_NORM.png" refonte/commun/details/
$PV - <<'P' || exit 4
import json; p="refonte/commun/details/details.json"; J=json.load(open(p,encoding="utf-8")); J["CASQUETTE"]={"cote_mm":96.0,"pixels":2048}; json.dump(J,open(p,"w",encoding="utf-8"),indent=1)
def change(p,a,b):
    t=open(p,encoding="utf-8",newline="").read()
    if b in t: print("deja fait",p); return
    assert t.count(a)==1,(p,a); open(p,"w",encoding="utf-8",newline="").write(t.replace(a,b)); print("change",p)
change("cockpit_d/socle/grains.py","COMPOSITE=1.0, PANNEAU=.5)","COMPOSITE=1.0, PANNEAU=.5, CASQUETTE=1.0)")
m="cockpit_d/zones/coque/travail/monte_tex.py"; change(m,'CUIR=["coque_bas", "coque_casquette"]','CUIR=["coque_bas"], CASQUETTE=["coque_casquette"]'); '(28, 27, 30), .80,' in open(m,encoding="utf-8").read() or change(m,'("coque_casquette", (31, 30, 34), .60,','("coque_casquette", (28, 27, 30), .88,'); change(m,'("coque_casquette", (28, 27, 30), .88,','("coque_casquette", (28, 27, 30), .80,')
P
LIMITE=600 bl "$D/pose_blend.py" "H:/TBM 980/TBM 960/TBM projet tempo/$Q/coque_bas.blend" "$D/coque_bas_neuf.blend" > "$D/pose_blend.log" 2>&1; grep -q "^ecrit" "$D/pose_blend.log" || { echo "ARRET blender"; tail -5 "$D/pose_blend.log"; exit 5; }
cp "$D/coque_bas_neuf.blend" $Q/coque_bas.blend && cp "$D"/texture/CKP_COQUE_{ALBD,COMP,NORM}.png $Q/texture/ && echo "POSE $(date +%H:%M)"
