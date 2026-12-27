# usage: grille.py src dst x0 y0 x1 y1 zoom step [contrast]  : crop with pixel ruler in ORIGINAL px on 4 sides
import sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
Image.MAX_IMAGE_PIXELS=None
s,d=sys.argv[1:3]; x0,y0,x1,y1=map(int,sys.argv[3:7]); z=float(sys.argv[7]); st=int(sys.argv[8]); c=float(sys.argv[9]) if len(sys.argv)>9 else 1.1
im=Image.open(s)
if im.mode in('RGBA','LA','P'):
    im=im.convert('RGBA'); bg=Image.new('RGBA',im.size,(140,170,200,255)); im=Image.alpha_composite(bg,im)
im=im.convert('RGB').crop((x0,y0,x1,y1)); W,H=im.size; im=im.resize((int(W*z),int(H*z)),Image.LANCZOS); im=ImageEnhance.Contrast(im).enhance(c)
g=ImageDraw.Draw(im); f=ImageFont.truetype('arial.ttf',14); w,h=im.size
for X in range((x0//st+1)*st,x1,st):
    u=(X-x0)*z; L=24 if (X//st)%5==0 else 11
    g.line((u,0,u,L),fill=(255,0,0)); g.line((u,h-L,u,h),fill=(255,0,0))
    if (X//st)%5==0: g.text((u+2,8),str(X),fill=(255,0,0),font=f); g.text((u+2,h-24),str(X),fill=(255,0,0),font=f)
for Y in range((y0//st+1)*st,y1,st):
    v=(Y-y0)*z; L=24 if (Y//st)%5==0 else 11
    g.line((0,v,L,v),fill=(255,0,0)); g.line((w-L,v,w,v),fill=(255,0,0))
    if (Y//st)%5==0: g.text((26,v-8),str(Y),fill=(255,0,0),font=f); g.text((w-66,v-8),str(Y),fill=(255,0,0),font=f)
im.save(d,quality=92); print(im.size)
