from PIL import Image,ImageDraw,ImageFont; C="refonte/retours_copie6/console/"; Q="refonte/retours_copie6/"; B="cockpit_d/zones/console/brouillon/"; v=C+"vues/"; f=lambda s:ImageFont.truetype("C:/Windows/Fonts/arial.ttf",s)
A=C+"repare/av/"; R_=C+"repare/ap/"; F=(0,0,1200,800)
L=[("1. Soufflet du levier de puissance (vraie cuisson, vraie lumière, export d'essai ; pas encore dans le jeu)",[(B+"V_console.jpg",(330,150,1250,1010),"Modèle : vrai TBM 960"),(A+"pt26.jpg",(300,80,1000,800),"AVANT (copie 6), entre IDLE et MAX"),(R_+"pt26.jpg",(300,80,1000,800),"APRÈS, même cadrage"),(R_+"r14.jpg",(330,60,950,700),"APRÈS, levier à IDLE"),(R_+"pr0.jpg",(50,250,850,800),"APRÈS, levier à REV")]),
("2. Fente des volets",[(B+"B_volets.jpg",(200,100,1300,1500),"Vrai 960 (pièces vertes\nvisibles au flash)"),(Q+"photo_01.png",(230,90,470,300),"Copie 6 en jeu (photo 01)"),(A+"fen.jpg",(300,200,800,700),"AVANT"),(R_+"fen.jpg",(300,200,800,700),"APRÈS : noir mat, fond fermé")]),
("3. Casier à droite de la planche",[(Q+"photo_05.png",None,"Modèle de qualité : 930 (photo 05)"),(A+"cz1.jpg",(0,0,1200,560),"AVANT, œil du pilote"),(R_+"cz1.jpg",(0,0,1200,560),"APRÈS, œil du pilote")]),
("3 bis. Casier de face, et tablette rangée",[("cockpit_d/zones/planche_centre/travail/ref/01c_petit.jpg",(945,265,1185,350),"Modèle : vrai TBM 960 (agrandi)"),(A+"cz2.jpg",(0,0,1200,560),"AVANT, de face"),(R_+"cz2.jpg",(0,0,1200,560),"APRÈS, de face"),(R_+"tb0.jpg",(0,80,1200,640),"APRÈS, tablette rangée")]),
("4. Bandeau du plafond",[("refonte/porte6/refs/video_n1253c/08_bandeau_plafond.jpg",(0,0,1268,720),"Modèle : vrai TBM 960"),(A+"plaf.jpg",(0,120,860,800),"AVANT, œil du pilote : bord dentelé, filet du haut caché"),(R_+"plaf.jpg",(0,120,860,800),"APRÈS, même cadrage")]),
("4 bis. Bord du bandeau, de près",[(A+"p1.jpg",(0,250,760,800),"AVANT"),(R_+"p1.jpg",(0,250,760,800),"APRÈS : bord net, cadre fermé")])]
H=430; R=[]
for t,c in L:
    I=[]
    for p,b,l in c: im=Image.open(p).convert("RGB"); im=im.crop(tuple(min(x,m) for x,m in zip(b,(im.width,im.height)*2))) if b else im; I.append((im.resize((im.width*H//im.height,H),3),l))
    w=sum(i.width for i,_ in I)+10*(len(I)-1); r=Image.new("RGB",(w,H+112),(245,245,245)); d=ImageDraw.Draw(r); d.text((8,6),t,(0,0,0),f(30)); x=0
    for i,l in I: r.paste(i,(x,48)); d.multiline_text((x+6,H+52),l,(20,20,20),f(22)); x+=i.width+10
    R.append(r)
W=2600; R=[r if r.width<=W else r.resize((W,r.height*W//r.width),3) for r in R]; P=Image.new("RGB",(W,sum(r.height+14 for r in R)),(245,245,245)); y=0
for r in R: P.paste(r,(0,y)); y+=r.height+14
P.save(C+"planche.png"); print(P.size)
