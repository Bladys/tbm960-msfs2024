# usage: tourne.py src dst angle zoom x0 y0 x1 y1 [contrast]  (rotate about image centre, then crop in rotated frame; grid ticks each 20 px)
import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
s,d,a,z,x0,y0,x1,y1=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),*map(int,sys.argv[5:9])
c=float(sys.argv[9]) if len(sys.argv)>9 else 1.15
im=Image.open(s).convert('RGB'); im=im.rotate(a,resample=Image.BICUBIC,expand=True); print('rot size',im.size)
im=im.crop((x0,y0,x1,y1)); W,H=im.size; im=im.resize((int(W*z),int(H*z)),Image.LANCZOS); im=ImageEnhance.Contrast(im).enhance(c)
g=ImageDraw.Draw(im); f=ImageFont.truetype('arial.ttf',13)
for X in range((x0//20+1)*20,x1,20):
    u=(X-x0)*z; L=16 if X%100 else 30
    g.line((u,0,u,L),fill=(255,0,0),width=1); 
    if X%40==0: g.text((u+2,2),str(X),fill=(255,0,0),font=f)
for Y in range((y0//20+1)*20,y1,20):
    v=(Y-y0)*z; g.line((0,v,14,v),fill=(255,0,0),width=1); g.text((16,v-7),str(Y),fill=(255,0,0),font=f)
im.save(d,quality=90); print(im.size)
