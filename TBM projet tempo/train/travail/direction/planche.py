"""planche.py sortie.jpg largeur_vignette n_par_ligne image[:x0,y0,x1,y1] ... : assemble des vignettes (recadrees) avec leur nom"""
import sys
from PIL import Image, ImageDraw, ImageFont
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction/"
S,L,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); I=[]
for a in sys.argv[4:]:
    p,_,c=a.partition("@"); im=Image.open(p if ":" in p else D+p).convert("RGB")
    if c: im=im.crop([int(float(v)) for v in c.split(",")])
    im=im.resize((L,int(im.height*L/im.width)),Image.LANCZOS); d=ImageDraw.Draw(im); d.text((6,4),p.split("/")[-1],fill=(255,60,60),font=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",16)); I.append(im)
R=[I[i:i+N] for i in range(0,len(I),N)]; H=[max(i.height for i in r) for r in R]; P=Image.new("RGB",(L*N,sum(H)),(30,30,30)); y=0
for r,h in zip(R,H):
    for k,i in enumerate(r): P.paste(i,(k*L,y))
    y+=h
P.save(S if ":" in S else D+S,quality=90); print(P.size)
