import sys
from PIL import Image, ImageEnhance, ImageOps
# usage: crop.py src out l t r b scale [gamma] [contrast] [autocontrast 0/1]
src,out,l,t,r,b,s=sys.argv[1:8]
gamma=float(sys.argv[8]) if len(sys.argv)>8 else 1.0
con=float(sys.argv[9]) if len(sys.argv)>9 else 1.0
ac=int(sys.argv[10]) if len(sys.argv)>10 else 0
im=Image.open(src).convert('RGB')
print('source size',im.size)
im=im.crop((int(l),int(t),int(r),int(b)))
s=float(s)
im=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
if gamma!=1.0:
    lut=[min(255,int(255*((i/255.0)**(1.0/gamma)))) for i in range(256)]*3
    im=im.point(lut)
if ac: im=ImageOps.autocontrast(im,cutoff=0.5)
if con!=1.0: im=ImageEnhance.Contrast(im).enhance(con)
im.save(out,quality=94)
print('out',im.size,out)
