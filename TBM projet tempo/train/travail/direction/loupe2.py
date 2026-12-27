# Mosaique de decoupes agrandies d'une image quelconque : loupe2.py image sortie k x0,y0,x1,y1 [x0,y0,x1,y1 ...]
import sys
from PIL import Image, ImageDraw, ImageFont
src,s,k=sys.argv[1],sys.argv[2],float(sys.argv[3]); im=Image.open(src).convert("RGB"); f=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",12); L=[]
for b in sys.argv[4:]:
    x0,y0,x1,y1=[int(v) for v in b.split(",")]; q=im.crop((x0,y0,x1,y1)).resize((int((x1-x0)*k),int((y1-y0)*k)),Image.LANCZOS); d=ImageDraw.Draw(q); p=10 if k>=4 else 20 if k>=2.5 else 50
    for x in range((x0+p-1)//p*p,x1,p): d.line([((x-x0)*k,0),((x-x0)*k,q.height)],fill=(0,200,200),width=1); d.text(((x-x0)*k+2,1),str(x),fill=(0,255,255),font=f)
    for y in range((y0+p-1)//p*p,y1,p): d.line([(0,(y-y0)*k),(q.width,(y-y0)*k)],fill=(0,200,200),width=1); d.text((2,(y-y0)*k+1),str(y),fill=(255,255,0),font=f)
    L.append(q)
W=max(sum(q.width+6 for q in L[i:i+4]) for i in range(0,len(L),4)); H=sum(max(q.height for q in L[i:i+4])+6 for i in range(0,len(L),4)); o=Image.new("RGB",(W,H)); y=0
for i in range(0,len(L),4):
    x=0
    for q in L[i:i+4]: o.paste(q,(x,y)); x+=q.width+6
    y+=max(q.height for q in L[i:i+4])+6
o.save(s,quality=92); print(s,o.size)
