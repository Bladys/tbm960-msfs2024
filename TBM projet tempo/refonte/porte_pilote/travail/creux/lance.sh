cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh >/dev/null; cd refonte/porte_pilote/travail/creux; export PP_CACHE=1
for i in 1 2 3; do "$PY" -X utf8 -B regle.py ecrit > regle.log || { tail -3 regle.log; break; }; "$PY" -X utf8 -B prepare.py >/dev/null; done
bash essai2.sh t15 "garnitures:('haut',);bords_embrasure;details_porte" "sil;10.76,14.78,-109.5;17.17,18.24,-121.67;32|ar;12,18,-137;20,24.5,-144;54|coinav;8,14,-122;23,13,-116.5;40|siege;2,14,-128;22,12,-119;46" > t15.log 2>&1
"$PY" quatre.py t15 sil,ar,coinav,siege; "$PY" -c "
from PIL import Image
Image.open('t15_planche.png').resize((1600,1067)).save('t15_p.jpg',quality=88)"
"$PY" -X utf8 -B jeu.py > jeu.log 2>&1
