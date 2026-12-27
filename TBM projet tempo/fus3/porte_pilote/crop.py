# crop.py sortie taille photo:x,y,a:demi[:gamma] ...   -> vignettes cote a cote, centrees sur un point du repere ; demi = demi-cote en pouces
import sys, os, numpy as np
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
os.chdir(W+"fuselage/pointage"); sys.path[:0]=[W+"fuselage/pointage"]
from calque import proj, CAM
from PIL import Image, ImageDraw
out, T = sys.argv[1], int(sys.argv[2]); L=[]
for s in sys.argv[3:]:
    q=s.split(":"); ph=q[0]; c=np.array([float(v) for v in q[1].split(",")]); d=float(q[2]); g=float(q[3]) if len(q)>3 else 1.0
    P=proj(ph,[c,c+[0,1,0],c+[0,0,1]]); k=np.linalg.norm(P[1]-P[0])
    im=Image.open("photos/%s.jpg"%ph).convert("RGB"); r=d*k; b=(P[0,0]-r,P[0,1]-r,P[0,0]+r,P[0,1]+r); im=im.crop(tuple(int(v) for v in b)).resize((T,T),Image.LANCZOS)
    if g!=1: im=im.point([int(255*(i/255)**(1/g)) for i in range(256)]*3)
    ImageDraw.Draw(im).text((5,5),"%s %.1f px/po"%(ph,k),fill=(255,255,0)); L.append(im)
n=min(len(L),4); R=(len(L)+n-1)//n; I=Image.new("RGB",(n*(T+6),R*(T+6)))
for i,im in enumerate(L): I.paste(im,((i%n)*(T+6),(i//n)*(T+6)))
I.save(out,quality=92); print(out,I.size)
