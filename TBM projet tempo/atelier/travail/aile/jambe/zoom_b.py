# agrandissement de la photo b gradue en pixels d'origine
import sys, redresse as rd
from PIL import Image, ImageDraw, ImageEnhance
x0,y0,x1,y1,z=map(float,sys.argv[1:6]); o=sys.argv[6]; src=sys.argv[7] if len(sys.argv)>7 else 'photos/daher_trappe_basse_b.jpg'; c=float(sys.argv[8]) if len(sys.argv)>8 else 1.2
im=Image.open(rd.D+src if ':' not in src else src).convert('RGB').crop((int(x0),int(y0),int(x1),int(y1))).resize((int((x1-x0)*z),int((y1-y0)*z)),Image.LANCZOS); im=ImageEnhance.Contrast(im).enhance(c); d=ImageDraw.Draw(im)
p=10 if z>=4 else 20
for k in range(int(x0//p+1)*p,int(x1)+1,p): X=(k-x0)*z; d.line([(X,0),(X,im.height)],fill=(0,140,255) if k%50 else (255,60,60),width=1); d.text((X+2,2),str(k),fill=(0,0,0))
for k in range(int(y0//p+1)*p,int(y1)+1,p): Y=(k-y0)*z; d.line([(0,Y),(im.width,Y)],fill=(0,140,255) if k%50 else (255,60,60),width=1); d.text((2,Y+1),str(k),fill=(0,0,0))
im.save(o); print(o,im.size)
