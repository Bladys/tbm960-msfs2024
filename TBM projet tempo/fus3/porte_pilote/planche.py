# planche.py sortie colonnes largeur image...  -> assemble des images
import sys
from PIL import Image, ImageDraw
out,n,T=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); L=[]
for f in sys.argv[4:]:
    im=Image.open(f).convert("RGB"); im=im.resize((T,int(im.height*T/im.width)),Image.LANCZOS); ImageDraw.Draw(im).text((6,6),f.replace("\\","/").split("/")[-1],fill=(255,0,0)); L.append(im)
R=[L[i:i+n] for i in range(0,len(L),n)]; H=[max(i.height for i in r) for r in R]; I=Image.new("RGB",(n*(T+6),sum(H)+6*len(H)),(0,0,0)); y=0
for r,h in zip(R,H):
    for i,im in enumerate(r): I.paste(im,(i*(T+6),y))
    y+=h+6
I.save(out,quality=92); print(out,I.size)
