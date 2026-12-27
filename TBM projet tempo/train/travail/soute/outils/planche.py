# assemble des images : planche.py sortie colonnes largeur image... ; le nom est ecrit dans le coin
import sys, os; from PIL import Image, ImageDraw, ImageFont
o,c,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); I=[]
for f in sys.argv[4:]:
    i=Image.open(f).convert("RGB"); i=i.resize((w,int(i.height*w/i.width)),Image.LANCZOS); g=ImageDraw.Draw(i); F=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",18); g.text((8,6),os.path.basename(f)[:-4],fill=(255,255,0),font=F); I.append(i)
L=[I[k:k+c] for k in range(0,len(I),c)]; H=[max(i.height for i in l) for l in L]; r=Image.new("RGB",(w*c,sum(H))); y=0
for l,h in zip(L,H):
    for k,i in enumerate(l): r.paste(i,(w*k,y))
    y+=h
r.save(o,quality=90); print(o,r.size)
