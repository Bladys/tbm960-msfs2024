import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
# crop.py entree sortie x0 y0 x1 y1 [largeur max]
e,s,x0,y0,x1,y1=sys.argv[1:7]; im=Image.open(e).convert("RGB"); W,H=im.size
v=[float(v) for v in (x0,y0,x1,y1)]
if max(v)<=1: v=[v[0]*W,v[1]*H,v[2]*W,v[3]*H]
c=im.crop([int(k) for k in v]); m=int(sys.argv[7]) if len(sys.argv)>7 else 1600
r=m/c.size[0]; c=c.resize((m,int(c.size[1]*r)),Image.LANCZOS) if r!=1 else c
c.save(s); print(im.size, v, c.size)
