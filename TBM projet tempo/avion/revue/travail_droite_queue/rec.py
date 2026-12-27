import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
# rec.py entree sortie x0 y0 x1 y1 [largeur max]
e,s,x0,y0,x1,y1=sys.argv[1:7]; lm=int(sys.argv[7]) if len(sys.argv)>7 else 1800
im=Image.open(e).convert("RGB"); W,H=im.size
f=lambda v,m: int(float(v)*m) if '.' in v else int(v)
b=(f(x0,W),f(y0,H),f(x1,W),f(y1,H)); c=im.crop(b)
if c.width>lm: c=c.resize((lm,int(c.height*lm/c.width)),Image.LANCZOS)
elif c.width<lm*.6:
    k=lm*.8/c.width; c=c.resize((int(c.width*k),int(c.height*k)),Image.BICUBIC)
c.save(s,quality=92); print(W,H,b,c.size)
