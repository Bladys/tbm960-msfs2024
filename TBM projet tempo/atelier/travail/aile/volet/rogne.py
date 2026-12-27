# rogne.py <source relative a REF ou absolue> <sortie.jpg> x0 y0 x1 y1 [largeur sortie]
import sys, os
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
R="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/"
S="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet/ref/"
f,o,x0,y0,x1,y1=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:7]); L=int(sys.argv[7]) if len(sys.argv)>7 else 1500
im=Image.open(f if ":" in f else R+f).convert("RGB"); c=im.crop((x0,y0,x1,y1)); k=L/c.width; c=c.resize((L,int(c.height*k)),Image.LANCZOS)
d=ImageDraw.Draw(c); pas=int(sys.argv[8]) if len(sys.argv)>8 else 0
if pas:
    for x in range((x0//pas+1)*pas,x1,pas): X=(x-x0)*k; d.line([(X,0),(X,12)],fill=(255,0,0),width=2); d.text((X+3,0),str(x),fill=(255,0,0))
    for y in range((y0//pas+1)*pas,y1,pas): Y=(y-y0)*k; d.line([(0,Y),(12,Y)],fill=(255,0,0),width=2); d.text((14,Y-6),str(y),fill=(255,0,0))
c.save(S+o,quality=92); print(o,c.size,"k=%.2f"%k)
