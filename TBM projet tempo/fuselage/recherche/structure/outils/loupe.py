# agrandit une zone et y trace une grille en pixels de l'image source : loupe.py src dst x0 y0 x1 y1 facteur pas
import sys
from PIL import Image, ImageDraw, ImageEnhance
src,dst=sys.argv[1:3]; x0,y0,x1,y1=[int(v) for v in sys.argv[3:7]]; k=float(sys.argv[7]); pas=int(sys.argv[8])
im=Image.open(src).convert("RGB").crop((x0,y0,x1,y1)); im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
im=ImageEnhance.Contrast(im).enhance(1.35)
d=ImageDraw.Draw(im)
X=(x0//pas+1)*pas
while X<x1:
    d.line([((X-x0)*k,0),((X-x0)*k,im.height)],fill=(255,0,0) if X%(5*pas)==0 else (255,150,0),width=1); d.text(((X-x0)*k+2,2),str(X),fill=(255,0,0)); X+=pas
Y=(y0//pas+1)*pas
while Y<y1:
    d.line([(0,(Y-y0)*k),(im.width,(Y-y0)*k)],fill=(0,0,255) if Y%(5*pas)==0 else (90,140,255),width=1); d.text((2,(Y-y0)*k+2),str(Y),fill=(0,0,255)); Y+=pas
im.save(dst); print(im.size)
