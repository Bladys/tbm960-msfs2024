from PIL import Image,ImageDraw,ImageFont
Q="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/parois/"; V=Q+"v/"; R="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/refs/video_n1253c/"; F=ImageFont.truetype("arialbd.ttf",22); W,H=660,440
def vrai(f,b):
    im=Image.open(R+f).convert("RGB"); im=im.crop(b) if b else im; r=max(W/im.width,H/im.height); im=im.resize((round(im.width*r),round(im.height*r)),3); x,y=(im.width-W)//2,(im.height-H)//2; return im.crop((x,y,x+W,y+H))
L=[("1. Montant central, œil pilote","m1",("09_pare_soleil_montant_central.jpg",None)),("1. Le même, de près","z1",("09_pare_soleil_montant_central.jpg",(300,300,1000,720))),("1. Montant central, œil copilote","c1",("06_casquette_bout_droit.jpg",None)),("2. Penché au-dessus de la planche, à gauche","g1",("04_casquette_bout_gauche.jpg",None)),("2. Penché au-dessus de la planche, à droite","d1",("06_casquette_bout_droit.jpg",(100,0,1280,720))),("3. Sol, limite poste / cabine","s3",None)]
P=Image.new("RGB",(3*W+20,60+len(L)*(H+36)),"white"); d=ImageDraw.Draw(P); 
for i,t in enumerate(("AVANT (copie 6, casquette neuve)","APRÈS (essai hors jeu, teinte unie, ombres pas cuites)","LE VRAI 960")): d.text((10+i*(W+10),14),t,fill="black",font=F)
for j,(t,v,r) in enumerate(L):
    y=50+j*(H+36); d.text((10,y+4),t,fill=(150,0,0),font=F); y+=32
    for i,a in enumerate("bn"): P.paste(Image.open(V+"%s_%s.png"%(a,v)).convert("RGB").resize((W,H),3),(i*(W+10),y))
    if r: P.paste(vrai(*r),(2*(W+10),y))
    else: d.text((2*(W+10)+20,y+200),"pas de photo à ce cadrage",fill="gray",font=F)
P.save(Q+"planche.png")
