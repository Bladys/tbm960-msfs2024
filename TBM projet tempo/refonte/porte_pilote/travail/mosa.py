# mosa.py <sortie.jpg> <largeur vignette> <colonnes> <images...>  : planche rapide ; image[@x0,y0,x1,y1] en fractions
import sys
from PIL import Image, ImageDraw
s,w,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); L=[]
for a in sys.argv[4:]:
    p,_,r=a.partition("@"); i=Image.open(p).convert("RGB")
    if r: q=[float(t) for t in r.split(",")]; i=i.crop((int(q[0]*i.width),int(q[1]*i.height),int(q[2]*i.width),int(q[3]*i.height)))
    i=i.resize((w,max(1,round(i.height*w/i.width))),Image.LANCZOS); ImageDraw.Draw(i).text((6,4),p.replace("\\","/").split("/")[-1],fill=(255,0,0)); L.append(i)
R=[L[k:k+c] for k in range(0,len(L),c)]; H=[max(i.height for i in r) for r in R]
o=Image.new("RGB",(w*c,sum(H)),(20,20,20)); y=0
for r,h in zip(R,H):
    for k,i in enumerate(r): o.paste(i,(k*w,y))
    y+=h
o.save(s,quality=88)
