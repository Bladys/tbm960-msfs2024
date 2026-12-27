# agrandit et egalise localement le contraste (CLAHE simple) ; args : src dst x0 y0 x1 y1 echelle pas
import sys, numpy as np
from PIL import Image, ImageDraw, ImageOps
from scipy.ndimage import gaussian_filter
s,d=sys.argv[1:3]; x0,y0,x1,y1=map(int,sys.argv[3:7]); k=float(sys.argv[7]); p=int(sys.argv[8])
im=Image.open(s).convert('RGB').crop((x0,y0,x1,y1)); a=np.array(im).astype(float); g=a.mean(2)
m=gaussian_filter(g,25); sd=np.sqrt(gaussian_filter((g-m)**2,25))+4
z=np.clip(128+(g-m)/sd*55,0,255).astype(np.uint8)
o=Image.fromarray(z).resize((int((x1-x0)*k),int((y1-y0)*k)),Image.LANCZOS).convert('RGB'); dr=ImageDraw.Draw(o)
for x in range((x0//p+1)*p,x1,p): dr.line([((x-x0)*k,0),((x-x0)*k,o.height)],fill=(255,60,60),width=1); dr.text(((x-x0)*k+2,1),str(x),fill=(255,220,0))
for y in range((y0//p+1)*p,y1,p): dr.line([(0,(y-y0)*k),(o.width,(y-y0)*k)],fill=(255,60,60),width=1); dr.text((2,(y-y0)*k+1),str(y),fill=(255,220,0))
o.save(d); print(o.size)
