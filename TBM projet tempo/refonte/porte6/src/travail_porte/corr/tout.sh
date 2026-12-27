cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; C="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_porte/corr"; cd "$C/essai"; rm -f fin.txt p3.jpg
bl "$C/lit.py" "$C/casq.npz" "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/sortie/casquette_porte.blend" >/dev/null; "$PY" "$C/b2.py" > b2.log
bl "$C/essai/monte.py" > monte.log 2>&1; "$PY" export.py > export.log 2>&1
(FOND=1 "$PY" vues_essai.py apres jeu 640 coin_pres coin_oeil coin_av; "$PY" - <<'P'
from PIL import Image
L=["coin_pres","coin_oeil","coin_av"]; s=Image.new("RGB",(1920,427))
for k,n in enumerate(L): s.paste(Image.open("vues/apres_jeu_%s_f.jpg"%n).resize((640,427)),(k*640,0))
s.save("p3.jpg",quality=86)
P
) & LIMITE=1500 bl "$C/essai/mesures.py" > mesures.log 2>&1; wait; echo ok > fin.txt
