# agrandit une zone et trace une grille en pixels de l'image d'origine
import sys
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS=None
src,out,x0,y0,x1,y1,k,pas=sys.argv[1],sys.argv[2],*[int(v) for v in sys.argv[3:9]]
g=float(sys.argv[9]) if len(sys.argv)>9 else 1.0
im=Image.open(src).convert("RGB").crop((x0,y0,x1,y1)).resize(((x1-x0)*k,(y1-y0)*k),Image.BICUBIC)
if g!=1: im=im.point(lambda v:int(255*((v/255.0)**g)))
d=ImageDraw.Draw(im)
f=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",13)
for x in range((x0//pas+1)*pas,x1,pas):
    X=(x-x0)*k; d.line([(X,0),(X,im.size[1])],fill=(255,0,0) if x%(5*pas)==0 else (255,150,150),width=1); d.text((X+2,2),str(x),fill=(255,0,0),font=f)
for y in range((y0//pas+1)*pas,y1,pas):
    Y=(y-y0)*k; d.line([(0,Y),(im.size[0],Y)],fill=(0,0,255) if y%(5*pas)==0 else (150,150,255),width=1); d.text((2,Y+1),str(y),fill=(0,0,255),font=f)
im.save(out,quality=92); print(out,im.size)
