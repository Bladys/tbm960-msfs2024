from PIL import Image, ImageDraw, ImageFont
f=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",22); g=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",30); V="../../porte6/refs/video_n1253c/"
W,H=640,512; R=[("BOUT GAUCHE, oeil pilote","../photo_08.png","modele de qualite (photo 08)","p08"),("BOUT GAUCHE, oeil copilote",V+"04_casquette_bout_gauche.jpg","vrai TBM 960","cg"),("BOUT DROIT, oeil pilote",V+"14_casquette_droite_casier_soleil.jpg","vrai TBM 960","yd"),("LOBE DE PRES",V+"06_casquette_bout_droit.jpg","vrai TBM 960, bout droit","lob"),("PENCHE EN AVANT","../photo_12.png","modele de qualite (photo 12)","co"),("GRAIN",V+"13_casquette_gauche_grain.jpg","vrai TBM 960","gr")]
c=Image.new("RGB",(4*W+30,len(R)*(H+40)+90),(24,24,26)); d=ImageDraw.Draw(c); d.text((12,10),"Casquette, reprise du 27/12 : apercu HORS JEU ; lumiere et ombres des parois pas encore recuites (tache sombre des montants : cuite dans la carte des parois)",font=g,fill=(255,255,255)); d.text((12,52),"Photo  |  copie 6 (meme apercu hors jeu)  |  version refusee au controle  |  version reprise. Meme cadrage pour les trois dernieres ; photo cadree au plus proche.",font=f,fill=(200,200,200))
for i,(n,p,t,v) in enumerate(R):
    y=90+i*(H+40)
    for k,(q,u) in enumerate(((p,n+" : "+t),("c6_%s.jpg"%v,"copie 6"),("r1_%s.jpg"%v,"refusee"),("r2_%s.jpg"%v,"reprise"))):
        im=Image.open(q).convert("RGB"); s=min(W/im.width,H/im.height); im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS); x=k*(W+10); c.paste(im,(x+(W-im.width)//2,y+34+(H-im.height)//2)); d.text((x+6,y+4),u,font=f,fill=(255,220,120))
c.save("planche.png")
