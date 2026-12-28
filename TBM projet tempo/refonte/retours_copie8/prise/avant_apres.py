# avant_apres.py <nom avant> <nom apres> : vrai 960 | copie 9 | nouvelle forme, trois angles + vue du siege
import sys
from PIL import Image, ImageDraw, ImageFont
g0,g1=sys.argv[1:3]; p="refonte/retours_copie8/porte/"; ou=lambda n:Image.open(p+n+".jpg"); F=ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf",26); f=ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf",20); H=470; r=[]
for v,titre in (("p34","Ta photo 1"),("n02","Ta photo 2 (prise depuis le siège de droite)"),("fhp","F-HAHF")):
    a,b=ou(g0+"_"+v),ou(g1+"_"+v); w=(a.width-6)//2; T=[a.crop((0,0,w,a.height)),a.crop((a.width-w,0,a.width,a.height)),b.crop((b.width-w,0,b.width,b.height))]
    c=dict(p34=(0,40,w,600),n02=(150,150,900,650),fhp=(0,60,w,520))[v]; T=[t.crop(c) for t in T]; r.append((titre,[t.resize((int(t.width*H/t.height),H),Image.LANCZOS) for t in T]))
W=max(sum(t.width+8 for t in T) for _,T in r); R=Image.new("RGB",(W+20,(H+44)*3+50),(24,26,30)); d=ImageDraw.Draw(R); y=8
d.text((12,y),"Prise de main du montant :  le vrai 960  |  copie 9  |  nouvelle forme  (calcul hors du jeu)",font=F,fill=(240,240,240)); y+=42
for titre,T in r:
    d.text((12,y),titre,font=f,fill=(190,200,210)); y+=30; x=10
    for t in T: R.paste(t,(x,y)); x+=t.width+8
    y+=H+14
a,b=ou(g0+"_prises"),ou(g1+"_prises"); k=[q.crop((0,0,664,590)).resize((332,295)) for q in (a,b)]; x=W-332*2-10; y=(H+44)*2+80
for t,n in zip(k,("copie 9, du siège","nouvelle, du siège")): R.paste(t,(x,y)); d.text((x+4,y+300),n,font=f,fill=(190,200,210)); x+=340
R.save("refonte/retours_copie8/prise/avant_apres_prise.jpg",quality=91); print(R.size)
