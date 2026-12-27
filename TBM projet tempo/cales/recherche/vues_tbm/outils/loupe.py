"""loupe.py src out l t r b k [gamma] [pas]  : agrandissement avec quadrillage gradue en pixels de la photo entiere."""
import sys
from PIL import Image, ImageDraw
src,out=sys.argv[1:3]; l,t,r,b=map(float,sys.argv[3:7]); k=float(sys.argv[7]); g=float(sys.argv[8]) if len(sys.argv)>8 else 1; pas=int(sys.argv[9]) if len(sys.argv)>9 else 10
im=Image.open(src).convert('RGB').crop((int(l),int(t),int(r),int(b)))
if g!=1: im=im.point([min(255,int(255*(i/255)**(1/g))) for i in range(256)]*3)
im=im.resize((int(im.width*k),int(im.height*k)),Image.BICUBIC); d=ImageDraw.Draw(im)
x=int(l)-int(l)%pas+pas
while x<r:
    X=(x-int(l))*k; d.line([(X,0),(X,im.height)],fill=(0,255,255) if x%(5*pas)==0 else (0,110,110),width=1); d.text((X+2,2),str(x),fill=(255,255,0)); x+=pas
y=int(t)-int(t)%pas+pas
while y<b:
    Y=(y-int(t))*k; d.line([(0,Y),(im.width,Y)],fill=(255,0,255) if y%(5*pas)==0 else (110,0,110),width=1); d.text((2,Y+1),str(y),fill=(255,255,0)); y+=pas
im.save(out); print(out,im.size)
