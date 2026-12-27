# agrandit une zone d'une image avec des regles en pixels d'origine : regle.py image sortie x0 y0 x1 y1 zoom [gamma]
import sys
from PIL import Image,ImageDraw,ImageFont
im=Image.open(sys.argv[1]).convert("RGB"); x0,y0,x1,y1=map(int,sys.argv[3:7]); z=float(sys.argv[7]); g=float(sys.argv[8]) if len(sys.argv)>8 else 1
c=im.crop((x0,y0,x1,y1)).resize((int((x1-x0)*z),int((y1-y0)*z)),Image.LANCZOS)
if g!=1: c=c.point([min(255,int(255*(v/255)**(1/g))) for v in range(256)]*3)
m=34; o=Image.new("RGB",(c.width+m,c.height+m),"white"); o.paste(c,(m,m)); d=ImageDraw.Draw(o); f=ImageFont.truetype("arial.ttf",13); p=10 if z>=5 else 20
for x in range((x0+p-1)//p*p,x1,p):
    X=m+(x-x0)*z; d.line([(X,m-8),(X,m)],fill="black"); d.text((X-10,4),str(x),fill="black",font=f)
    for y in range((y0+p-1)//p*p,y1,p): Y=m+(y-y0)*z; d.line([(X-3,Y),(X+3,Y)],fill=(255,0,255)); d.line([(X,Y-3),(X,Y+3)],fill=(255,0,255))
for y in range((y0+p-1)//p*p,y1,p): Y=m+(y-y0)*z; d.line([(m-8,Y),(m,Y)],fill="black"); d.text((2,Y-8),str(y),fill="black",font=f)
o.save(sys.argv[2],quality=93); print(o.size)
