from PIL import Image, ImageDraw, ImageFont
f=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",24); g=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",30)
W,H=760,622; R=[("BOUT GAUCHE",[("../photo_08.png","modele (photo 08)"),("a_p08.jpg","avant"),("n_p08.jpg","apres")]),
("BOUT GAUCHE",[("../photo_03.png","photo 03 (notre avion en jeu)"),("a_p03.jpg","avant"),("n_p03.jpg","apres")]),
("BOUT DROIT",[("../photo_04.png","modele, autre angle (photo 04)"),("a_d08.jpg","avant"),("n_d08.jpg","apres")]),
("BOSSE ET GRAIN",[("../photo_11.png","defaut en jeu (photo 11)"),("as_p11.jpg","avant, grain applique a l'echelle"),("ns_p11.jpg","apres, grain applique a l'echelle")])]
c=Image.new("RGB",(3*W+20,len(R)*(H+44)+90),(24,24,26)); d=ImageDraw.Draw(c); d.text((12,10),"Casquette : apercu HORS JEU, lumiere d'ensemble et ombres des parois pas encore recuites",font=g,fill=(255,255,255)); d.text((12,50),"Les vues avant / apres d'une ligne ont le meme cadrage ; les photos sont cadrees au plus proche.",font=f,fill=(200,200,200))
for i,(n,L) in enumerate(R):
    y=90+i*(H+44)
    for k,(p,t) in enumerate(L):
        im=Image.open(p).convert("RGB"); s=min(W/im.width,H/im.height); im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS); x=k*(W+10); c.paste(im,(x+(W-im.width)//2,y+40+(H-im.height)//2)); d.text((x+8,y+6),n+" : "+t if k==0 else t,font=f,fill=(255,220,120))
c.save("planche.png")
