# $PY planche.py : img/prise/{a,b,c,d,e_zebre}.jpg et planche.jpg a trois colonnes (photo de l'utilisateur, version precedente *_v2.jpg, nouvelle)
from PIL import Image, ImageDraw, ImageFont
R="H:/TBM 980/TBM 960/TBM projet tempo/"; Q=R+"cockpit_d/references_930/photos_utilisateur_2512/930_"; I=R+"refonte/porte6/src/travail_prise/v3/i_%s.png"; S=R+"refonte/porte6/img/prise/"
o=lambda k: Image.open(I%k).convert("RGB")
for k in "abcdf": o(k).save(S+k+".jpg",quality=90)
h=800; Z=[o("za"),o("zc")]; Z=[i.resize((int(i.size[0]*h/i.size[1]),h),Image.LANCZOS) for i in Z]; A=Image.new("RGB",(Z[0].size[0]+Z[1].size[0]+8,h),"white"); A.paste(Z[0],(0,0)); A.paste(Z[1],(Z[0].size[0]+8,0)); A.save(S+"e_zebre.jpg",quality=90)
ph=lambda n,b=None: (lambda i: i.crop(b) if b else i)(Image.open(Q+n).convert("RGB")); v1=lambda k: Image.open(S+k+"_v2.jpg").convert("RGB")
P=[("a. Du dehors, à travers la glace",ph("prise_de_main_creux_cote_vitre.webp",(0,0,1368,1112)),"a"),("b. D'en dessous",ph("porte_4.webp"),"b"),("c. De l'intérieur, porte fermée",ph("prise_de_main_silhouette.jpg",(0,540,1171,1500)),"c"),("d. Porte ouverte",ph("prise_de_main_porte_ouverte.webp",(0,0,1400,1285)),"f")]
CT=R+"refonte/porte6/img/prise/controle_1/m_%s.png"; V3=R+"refonte/porte6/src/travail_prise/v3/ctl/m_%s.png"; f2=Image.open(S+"ma_verif/f.png").convert("RGB")
P+=[("e. Oeil du pilote, porte fermée : le creux est peint en ROUGE (version 3 : 0 pixel, reste un reflet sur le joint noir)",ph("prise_de_main_silhouette.jpg",(0,540,1171,1500)),"m_pilote"),("f. Porte ouverte, vue d'en dessous côté cabine : creux peint en ROUGE (version 3 : 0 pixel)",ph("prise_de_main_porte_ouverte.webp",(300,150,1100,750)),"m_ouverte_bas")]
def vieux(k): return Image.open(CT%k[2:]).convert("RGB") if k[:2]=="m_" else f2 if k=="f" else v1(k)
def neuf(k): return Image.open(V3%k[2:]).convert("RGB") if k[:2]=="m_" else o(k)
C=900; f=ImageFont.truetype("arialbd.ttf",30); g=ImageFont.truetype("arial.ttf",24); L=[]
for t,x,k in P:
    H=640 if k!="b" else 900; c=Image.new("RGB",(3*C+16,H+50),"white"); d=ImageDraw.Draw(c); d.text((6,8),t,font=f,fill=(20,20,20))
    for j,i in enumerate((x,vieux(k),neuf(k))):
        if k=="b" : i=i.crop((0,0,i.size[0],i.size[1]))
        r=min(C/i.size[0],H/i.size[1]); i=i.resize((int(i.size[0]*r),int(i.size[1]*r)),Image.LANCZOS); c.paste(i,(j*(C+8)+(C-i.size[0])//2,50))
    L.append(c)
A=Image.new("RGB",(3*C+16,50+sum(c.size[1]+12 for c in L)),"white"); d=ImageDraw.Draw(A)
for j,t in enumerate(("Photo de l'utilisateur (930)","Version 2 (précédente)","VERSION 3 (rendu hors du jeu)")): d.text((j*(C+8)+C/2,26),t,font=f,fill=(20,20,20) if j==2 else (110,110,110),anchor="mm")
y=50
for c in L: A.paste(c,(0,y)); y+=c.size[1]+12
A.save(S+"planche.jpg",quality=90); print(A.size)
