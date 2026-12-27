# $PY planche.py : img/prise/{a,b,c,d,f,g_rasant,e_zebre}.jpg et planche.jpg (photo, version 4, version 5)
from PIL import Image, ImageDraw, ImageFont
R="H:/TBM 980/TBM 960/TBM projet tempo/"; Q=R+"cockpit_d/references_930/photos_utilisateur_2512/930_"; P_=R+"refonte/porte6/src/travail_prise/"; S=R+"refonte/porte6/img/prise/"; O2=S+"controle_2/t/"
def cote(L,h): L=[i.resize((int(i.size[0]*h/i.size[1]),h),Image.LANCZOS) for i in L]; A=Image.new("RGB",(sum(i.size[0]+8 for i in L)-8,h),"white"); x=0; [(A.paste(i,(sum(j.size[0]+8 for j in L[:n]),0))) for n,i in enumerate(L)]; return A
def moitie(n,v,x0,x1):          # images de ctl3 : version 4 en haut, version 5 en bas
    i=Image.open(P_+"v5/ctl3/"+n+".jpg").convert("RGB"); h=i.size[1]//2; return i.crop((x0,0 if v==4 else h,x1,(0 if v==4 else h)+h-6))
def im(v,k):          # v : 4 ou 5
    if k[:2]=="k_": return Image.open(P_+"v%d/c2/"%v+k[2:]+".png").convert("RGB")
    if k=="p1": return cote([moitie("pince",v,0,620),moitie("pince",v,1252,1872)],560)
    if k=="p2": return cote([moitie("ergot",v,0,560),moitie("ergot",v,566,1126)],614)
    if k=="p3": return Image.open(P_+"v5/%s_j.png"%("j4" if v==4 else "jn")).convert("RGB")
    if k=="p4": return Image.open(P_+"v5/js_j.png").convert("RGB") if v==5 else None
    if k[:2]=="m_": return Image.open(P_+"v%d/ctl/%s.png"%(v,k)).convert("RGB")
    return Image.open(P_+"v%d/i_%s.png"%(v,k)).convert("RGB")
for k in "abcdf": im(4,k).save(S+k+"_v4.jpg",quality=90); im(5,k).save(S+k+".jpg",quality=90)
im(5,"k_ras_bas").save(S+"g_rasant_bas.jpg",quality=90); im(5,"k_ras_haut").save(S+"g_rasant_haut.jpg",quality=90)
cote([im(5,"za"),im(5,"zc")],800).save(S+"e_zebre.jpg",quality=90)
ph=lambda n,b=None: (lambda i: i.crop(b) if b else i)(Image.open(Q+n).convert("RGB"))
P=[("1. Œil du pilote",None,"k_pilote"),("2. Bout bas vu de l'œil du pilote, agrandi, et zèbre",None,"p1"),("3. Fond du creux, bout haut et bout bas",None,"p2"),("4. Joint bas de la glace de porte, support de tablette rangé",None,"p3"),("5. Même vue, support de tablette monté",None,"p4"),("a. Du dehors, à travers la glace",ph("prise_de_main_creux_cote_vitre.webp",(0,0,1368,1112)),"a"),("b. D'en dessous",ph("porte_4.webp"),"b"),("c. De l'intérieur, porte fermée",ph("prise_de_main_silhouette.jpg",(0,540,1171,1500)),"c"),("d. Porte ouverte",ph("prise_de_main_porte_ouverte.webp",(0,0,1400,1285)),"k_u_photo"),
 ("e. Œil du pilote, porte fermée : creux peint en ROUGE",None,"m_pilote"),("f. Porte ouverte, d'en dessous côté cabine : creux peint en ROUGE",None,"m_ouverte_bas"),("g. Lumière rasante, bout bas du bossage",None,"k_ras_bas"),("h. Lumière rasante, bout haut",None,"k_ras_haut")]
C=900; f=ImageFont.truetype("arialbd.ttf",30); L=[]
for t,x,k in P:
    H=640 if k!="b" else 900; c=Image.new("RGB",(3*C+16,H+50),"white"); d=ImageDraw.Draw(c); d.text((6,8),t,font=f,fill=(20,20,20))
    for j,i in enumerate((x,im(4,k),im(5,k))):
        if i is None: d.text((j*(C+8)+C/2,H/2+50),"(pas de photo à cet angle)" if j==0 else "(pas d'image de la version 4)",font=f,fill=(150,150,150),anchor="mm"); continue
        r=min(C/i.size[0],H/i.size[1]); i=i.resize((int(i.size[0]*r),int(i.size[1]*r)),Image.LANCZOS); c.paste(i,(j*(C+8)+(C-i.size[0])//2,50))
    L.append(c)
A=Image.new("RGB",(3*C+16,50+sum(c.size[1]+12 for c in L)),"white"); d=ImageDraw.Draw(A)
for j,t in enumerate(("Photo de l'utilisateur (930)","Version 4 (précédente)","VERSION 5 (rendu hors du jeu)")): d.text((j*(C+8)+C/2,26),t,font=f,fill=(20,20,20) if j==2 else (110,110,110),anchor="mm")
y=50
for c in L: A.paste(c,(0,y)); y+=c.size[1]+12
A.save(S+"planche.jpg",quality=88); print(A.size)
