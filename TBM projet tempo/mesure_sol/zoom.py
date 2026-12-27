# -*- coding: utf-8 -*-
"""zoom.py image x0 y0 x1 y1 facteur sortie [gamma] : agrandit une zone avec une graduation en pixels de l'image d'origine."""
import sys
from PIL import Image, ImageDraw
import numpy as np
f,x0,y0,x1,y1,k,s=sys.argv[1:8]; x0,y0,x1,y1=map(int,(x0,y0,x1,y1)); k=float(k); g=float(sys.argv[8]) if len(sys.argv)>8 else 1.0
im=Image.open(f).convert('RGB').crop((x0,y0,x1,y1)).resize((int((x1-x0)*k),int((y1-y0)*k)),Image.LANCZOS)
if g!=1: im=Image.fromarray((255*(np.asarray(im)/255.)**(1/g)).astype(np.uint8))
d=ImageDraw.Draw(im)
pas=10 if k>=5 else 20 if k>=3 else 50
for x in range((x0//pas+1)*pas,x1,pas): X=(x-x0)*k; d.line((X,0,X,6),fill=(255,0,255)); d.text((X+2,0),str(x),fill=(255,255,0))
for y in range((y0//pas+1)*pas,y1,pas): Y=(y-y0)*k; d.line((0,Y,6,Y),fill=(255,0,255)); d.text((8,Y-5),str(y),fill=(255,255,0))
im.save(s); print(im.size)
