# usage: coupe.py src dst x0 y0 x1 y1 [zoom] [contrast]
import sys
from PIL import Image, ImageOps, ImageEnhance
Image.MAX_IMAGE_PIXELS=None
src,dst=sys.argv[1],sys.argv[2]
im=Image.open(src)
im=im.convert('RGBA')
bg=Image.new('RGBA',im.size,(120,140,160,255)); bg.alpha_composite(im); im=bg.convert('RGB')
W,H=im.size
if len(sys.argv)>=7:
    x0,y0,x1,y1=[float(v) for v in sys.argv[3:7]]
    if max(x0,y0,x1,y1)<=1.0001: x0,x1=x0*W,x1*W; y0,y1=y0*H,y1*H
    im=im.crop((int(x0),int(y0),int(x1),int(y1)))
z=float(sys.argv[7]) if len(sys.argv)>7 else 1
if z!=1: im=im.resize((max(1,int(im.width*z)),max(1,int(im.height*z))),Image.LANCZOS)
if len(sys.argv)>8:
    c=float(sys.argv[8]); im=ImageOps.autocontrast(im,cutoff=0.5); im=ImageEnhance.Contrast(im).enhance(c)
im.save(dst,quality=92)
print(W,H,'->',im.size)
