# -*- coding: utf-8 -*-
"""pairz.py x0 y0 x1 y1 zoom nom agrandissement gamma : photo (agrandissement recale) a gauche, rendu <nom>.png a droite, memes pixels de 3l95vt."""
import sys, json
from PIL import Image, ImageDraw
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; T=W+"travail/trappes/"; R=json.load(open(T+"recale.json"))
x0,y0,x1,y1,k=map(float,sys.argv[1:6]); nom,ag=sys.argv[6:8]; g=float(sys.argv[8]) if len(sys.argv)>8 else 1.0
r=dict(s=1.0,dx=0.0,dy=0.0) if ag=="base" else R[ag]; im=Image.open(W+("vues/3l95vt.jpg" if ag=="base" else "aopa/%s.jpg"%ag)).convert("RGB"); b=((x0-r["dx"])/r["s"],(y0-r["dy"])/r["s"],(x1-r["dx"])/r["s"],(y1-r["dy"])/r["s"]); t=(int((x1-x0)*k),int((y1-y0)*k))
ph=im.resize(t,Image.LANCZOS,box=(max(0,b[0]),max(0,b[1]),min(im.size[0],b[2]),min(im.size[1],b[3]))) if b[0]>=0 and b[1]>=0 and b[2]<=im.size[0] and b[3]<=im.size[1] else im.crop(tuple(int(round(q)) for q in b)).resize(t,Image.LANCZOS)
ph=ph.point(lambda v:min(255,int((v/255)**g*255))); re=Image.open(T+"vues/c/%s.png"%nom).convert("RGB").resize(t,Image.LANCZOS)
o=Image.new("RGB",(t[0]*2+6,t[1]),(255,0,255)); o.paste(ph,(0,0)); o.paste(re,(t[0]+6,0)); d=ImageDraw.Draw(o)
for j in range(2):
    for x in range(int(x0)-int(x0)%10+10,int(x1),10):
        q=(x-x0)*k+j*(t[0]+6); d.line([(q,0),(q,6 if x%50 else 16)],fill=(0,140,255))
        if x%50==0: d.text((q+3,6),str(x),fill=(0,140,255))
    for y in range(int(y0)-int(y0)%10+10,int(y1),10):
        q=(y-y0)*k; X=j*(t[0]+6); d.line([(X,q),(X+(6 if y%50 else 16),q)],fill=(0,140,255))
        if y%50==0: d.text((X+18,q-6),str(y),fill=(0,140,255))
o.save(T+"vues/z_%s.jpg"%nom,quality=93); print("z_%s.jpg"%nom,o.size,"zone photo",[round(q,1) for q in b],im.size)
