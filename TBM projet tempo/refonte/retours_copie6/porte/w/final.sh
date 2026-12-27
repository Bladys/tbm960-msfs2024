cd "/h/TBM 980/TBM 960/TBM projet tempo"; . refonte/env.sh; export LIBRE_MO=900 ENGAGE_MO=2500; Q=refonte/retours_copie6/porte; D="H:/TBM 980/TBM 960/TBM projet tempo/$Q/w"
"$PY" - <<'P'
import numpy as np; D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/porte/w/"; p=[x for x in np.load(D+"mod.npz",allow_pickle=True)["pieces"] if not x["nom"].endswith("|vitre")]
np.savez(D+"mg.npz",pieces=np.array([x for x in p if not ("PP6_" in x["nom"] and "_D|" in x["nom"])],object)); np.savez(D+"mt.npz",pieces=np.array(p,object))
P
G=("prise=0.32,0.566,-3.62:0.545,0.535,-3.22:0.30::700x1000" "v24=-0.10,0.55,-3.42:0.56,0.52,-3.28:0.30::1100x750" "coin=0.32,0.60,-3.62:0.56,0.33,-3.12:0.42::1000x800" "seuil=0.32,0.62,-3.70:0.50,-0.02,-3.12:0.50::900x1000" "cop=0.32,0.566,-3.62:-0.56,0.05,-3.43:0.12::1000x800" "f3=0.20,0.45,-3.28:0.62,0.30,-3.08:0.30::1000x700" "f12=0.32,0.60,-3.62:0.59,0.345,-3.03:0.20::1000x800"  "plac=0.32,0.566,-3.62:0.565,0.262,-3.19:0.09::1200x800")
V=("fd=-0.32,0.60,-3.62:-0.60,0.36,-2.96:0.16::1000x800" "v20=0.10,0.50,-3.42:-0.55,0.53,-3.20:0.34::1100x750" "v06=-0.32,0.62,-3.62:-0.57,0.44,-3.09:0.30::1000x800")
C="cache=PORTE_PILOTE_MESH,PORTES_MESH"
nice -n 15 "$PY" -X utf8 -B $Q/w/vp.py "$D/v0" ao0 "${G[@]}" "${V[@]}" > $Q/w/vp0.log 2>&1
nice -n 15 "$PY" -X utf8 -B $Q/w/vp.py "$D/n2" ao0 "ajoute=$D/mg.npz,$D/div2.npz" "$C" "boite=-0.585,0.015,-3.465,-0.548,0.04,-3.405@COCKPIT_COQUE" "${G[@]}" > $Q/w/vp.log 2>&1
nice -n 15 "$PY" -X utf8 -B $Q/w/vp.py "$D/n2" ao0 "ajoute=$D/mt.npz" "$C,CABINE_MESH" "${V[@]}" > $Q/w/vp6.log 2>&1
"$PY" -X utf8 - <<'P'
from PIL import Image,ImageDraw,ImageFont
R="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/"; D=R+"porte/w/"; F=ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf",24); X=R+"../porte6/refs/"; N=X+"video_n1253c/"
L=[("Prise de main : vrai 960 (24)",N+"24_montant_joint_prise.jpg","v24",None),("Prise vue du siège, étiquette : photo 07",R+"photo_07.png","prise",None),("Prise du copilote : vrai 960 (20)",N+"20_prise_de_main_droite.jpg","v20",None),("Fente du coin : vrai 960",X+"03_v0xp_porte_fermee_vitre_plaque.png","f3",(640,0,1146,360)),("Fente du coin : photo 12",R+"photo_12.png","f12",(0,300,500,1000)),("Fente droite : vrai 960 (23)",N+"23_fente_droite.jpg","fd",None),("Coin bas : photo 04",R+"photo_04.png","coin",None),("Plaque des limites : photo 06",R+"photo_06.png","plac",(60,330,360,560)),("Capot devant l'échelle : photo 10",R+"photo_10.png","seuil",None),("Paroi du copilote : défaut vu en jeu",R+"photo_02.png","cop",(780,520,1100,720))]
h=560; lig=[]
for t,p,k,c in L:
    a=Image.open(p).convert("RGB"); a=a.crop(c) if c else a; I=[a]+[Image.open(D+x+"/"+k+".jpg").convert("RGB") for x in("v0","n2")]; I=[i.resize((round(i.size[0]*h/i.size[1]),h),Image.LANCZOS) for i in I]; I=[i if i.size[0]<=840 else i.crop(((i.size[0]-840)//2,0,(i.size[0]+840)//2,h)) for i in I]
    W=Image.new("RGB",(2560,h+44),(245,245,243)); d=ImageDraw.Draw(W)
    for j,(i,n) in enumerate(zip(I,(t,"avant (copie 6)","après (module reconstruit, pas encore cuit)"))): W.paste(i,(j*855,44)); d.text((j*855+4,8),n,font=F,fill=(20,20,20))
    lig.append(W)
P=Image.new("RGB",(2560,sum(w.size[1]+10 for w in lig)+50),(245,245,243)); y=0
for w in lig: P.paste(w,(0,y)); y+=w.size[1]+10
ImageDraw.Draw(P).text((8,y+8),"Avant et après : même cadrage, lumière du ciel seule, ombres cuites désactivées des deux côtés. Après : couleurs unies, grain et ombres à cuire. Rendu hors jeu.",font=F,fill=(20,20,20)); P.save(R+"porte/planche.png"); m=5*614; P.crop((0,0,2560,m)).resize((1707,m*2//3)).save(D+"pl1.jpg"); P.crop((0,m,2560,P.size[1])).resize((1707,(P.size[1]-m)*2//3)).save(D+"pl2.jpg")
P
