# -*- coding: utf-8 -*-
"""gradue.py <photo sans .jpg, depuis train/> x0 y0 x1 y1 zoom sortie gamma : agrandit une zone et la gradue en pixels de la photo."""
import sys
from PIL import Image, ImageOps, ImageDraw
B="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; T=B+"travail/trappes/"
n=sys.argv[1]; b=tuple(int(q) for q in sys.argv[2:6]); k=float(sys.argv[6]); out=sys.argv[7]; g=float(sys.argv[8]) if len(sys.argv)>8 else .7
im=Image.open((B if ":" not in n else "")+"%s.jpg"%n).convert("RGB").crop(b); t=(int((b[2]-b[0])*k),int((b[3]-b[1])*k)); a=ImageOps.autocontrast(im.resize(t,Image.LANCZOS).point(lambda v:min(255,int((v/255)**g*255))),cutoff=1); d=ImageDraw.Draw(a); C=(0,160,255)
for x in range(b[0]-b[0]%10+10,b[2],10): d.line([((x-b[0])*k,0),((x-b[0])*k,8 if x%50 else 22)],fill=C)
for y in range(b[1]-b[1]%10+10,b[3],10): d.line([(0,(y-b[1])*k),(8 if y%50 else 22,(y-b[1])*k)],fill=C)
for x in range(b[0]-b[0]%50+50,b[2],50): d.text(((x-b[0])*k+3,10),str(x),fill=C)
for y in range(b[1]-b[1]%50+50,b[3],50): d.text((24,(y-b[1])*k-6),str(y),fill=C)
a.save(T+"vues/"+out,quality=93); print(out,a.size)
