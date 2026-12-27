# usage: ail_vue.py <image> <sortie> <largeur max> [x0 y0 x1 y1 en fraction ou px] [agrandissement]
import sys
from PIL import Image, ImageOps
Image.MAX_IMAGE_PIXELS=None
src,out,wm=sys.argv[1],sys.argv[2],int(sys.argv[3])
im=Image.open(src)
im=ImageOps.exif_transpose(im).convert("RGB")
W,H=im.size
print("taille",W,H)
if len(sys.argv)>=8:
    b=[float(v) for v in sys.argv[4:8]]
    if max(b)<=1.0:
        b=[b[0]*W,b[1]*H,b[2]*W,b[3]*H]
    im=im.crop([int(round(v)) for v in b])
    print("recadre",[int(round(v)) for v in b],im.size)
w,h=im.size
s=wm/float(max(w,h))
if s!=1:
    im=im.resize((max(1,int(w*s)),max(1,int(h*s))),Image.LANCZOS)
if len(sys.argv)>=9:
    g=float(sys.argv[8])
    im=im.point(lambda v:int(255*((v/255.0)**g)))
im.save(out,quality=93)
print("sortie",out,im.size,"echelle",round(s,4))
