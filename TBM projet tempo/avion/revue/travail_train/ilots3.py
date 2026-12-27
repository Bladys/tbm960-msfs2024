import json,numpy as np
from PIL import Image,ImageDraw
Image.MAX_IMAGE_PIXELS=None
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; T=W+"avion/revue/travail_train/"; P=W+"avion/revue/projet/texture/"
R=json.load(open(T+"ilots.json"))
n=Image.open(P+"TBM960_CAPOT_NORM.png").convert("RGB"); a=Image.open(P+"TBM960_CAPOT_ALBD.png").convert("RGB"); s=n.size[0]; sa=a.size[0]; print("taille",n.size,a.size)
f=R["OUIES_VENTRE"]["f"]
# grandes faces : volets ; chercher les 4 cotes et la pente des plis dans l'atlas
g=[q for q in f if q[6]>.0010]
print(len(g))
uv=np.array([p for q in f if q[6]>.0010 for p in q[7]]); u0,v0=uv.min(0); u1,v1=uv.max(0); print("boite",[round(float(x)*s) for x in (u0,v0,u1,v1)])
m=12; b=(int(u0*s)-m,int((1-v1)*s)-m,int(u1*s)+m,int((1-v0)*s)+m); print(b)
c=n.crop(b); d=a.crop(tuple(int(x*sa/s) for x in b)); k=max(1,min(900//c.width,1000//c.height)); 
c=c.resize((c.width*k,c.height*k),Image.NEAREST); d=d.resize(c.size,Image.NEAREST)
for im in (c,d):
    D=ImageDraw.Draw(im)
Q=Image.new("RGB",(c.width*2+8,c.height),"white"); Q.paste(c,(0,0)); Q.paste(d,(c.width+8,0)); Q.save(T+"z_ouies_tex.png"); print(Q.size,k)
# voisines des grandes faces par les aretes laterales
q=g[0]; v=np.array(q[9]); print("sommets",(v/.0254).round(2).tolist())
