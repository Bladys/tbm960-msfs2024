# planche(sortie, colonnes, largeur, fichiers...) : assemble des images avec leur nom
import sys, os
from PIL import Image, ImageDraw
s, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L=[]
for f in sys.argv[4:]:
    im=Image.open(f).convert("RGB"); im=im.resize((w, int(im.height*w/im.width))); d=ImageDraw.Draw(im); d.rectangle((0,0,9*len(os.path.basename(f)),14), fill=(0,0,0)); d.text((3,1), os.path.basename(f), fill=(255,255,0)); L.append(im)
R=[L[i:i+c] for i in range(0,len(L),c)]; H=[max(i.height for i in r) for r in R]; P=Image.new("RGB",(c*w+6*(c-1), sum(H)+6*(len(R)-1)),(255,0,255)); y=0
for r,h in zip(R,H):
    x=0
    for i in r: P.paste(i,(x,y)); x+=w+6
    y+=h+6
P.save(s, quality=88); print(s, P.size)
