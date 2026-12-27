# usage: crop.py src out x y w h [maxsize] ; w=0 -> whole picture
import sys, warnings
warnings.filterwarnings("ignore")
from PIL import Image, ImageOps
Image.MAX_IMAGE_PIXELS=None
src,out=sys.argv[1:3]
im=Image.open(src); im=ImageOps.exif_transpose(im).convert("RGB")
a=[int(float(v)) for v in sys.argv[3:7]] if len(sys.argv)>=7 else [0,0,0,0]
m=int(sys.argv[7]) if len(sys.argv)>7 else 1600
g=float(sys.argv[8]) if len(sys.argv)>8 else 1.0
x,y,w,h=a
if w==0: w,h=im.size
c=im.crop((x,y,min(im.size[0],x+w),min(im.size[1],y+h)))
s=m/max(c.size)
if s!=1: c=c.resize((max(1,round(c.size[0]*s)),max(1,round(c.size[1]*s))),Image.LANCZOS)
if g!=1.0:
    lut=[min(255,int(((i/255)**(1/g))*255+.5)) for i in range(256)]*3
    c=c.point(lut)
c.save(out,quality=90)
print(im.size,'->',c.size)
