# usage: gamma.py src dst x0 y0 x1 y1 zoom gamma step : crop with rulers and lifted shadows
import sys
from PIL import Image,ImageDraw,ImageFont
import numpy as np
s,d=sys.argv[1:3]; x0,y0,x1,y1=map(int,sys.argv[3:7]); z=float(sys.argv[7]); ga=float(sys.argv[8]); st=int(sys.argv[9])
im=Image.open(s).convert('RGB').crop((x0,y0,x1,y1)); W,H=im.size; im=im.resize((int(W*z),int(H*z)),Image.LANCZOS); a=np.asarray(im).astype(float)/255; a=a**(1/ga); im=Image.fromarray((a*255).astype('uint8')); g=ImageDraw.Draw(im); f=ImageFont.truetype('arial.ttf',14)
for X in range((x0//st+1)*st,x1,st):
    u=(X-x0)*z; L=22 if (X//st)%5==0 else 10; g.line((u,0,u,L),fill=(255,0,0)); 
    if L==22: g.text((u+2,8),str(X),fill=(255,0,0),font=f)
for Y in range((y0//st+1)*st,y1,st):
    v=(Y-y0)*z; L=22 if (Y//st)%5==0 else 10; g.line((0,v,L,v),fill=(255,0,0))
    if L==22: g.text((25,v-8),str(Y),fill=(255,0,0),font=f)
im.save(d,quality=92); print(im.size)
