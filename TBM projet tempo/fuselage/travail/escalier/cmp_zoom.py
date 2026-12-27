# cmp_zoom.py photo rendu x0 y0 x1 y1 sortie [ech] : photo | photo + contour du rendu | rendu
import sys, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as N
ph,re,x0,y0,x1,y1,so=sys.argv[1],sys.argv[2],*map(float,sys.argv[3:7]),sys.argv[7]; k=float(sys.argv[8]) if len(sys.argv)>8 else 2
A=Image.open(ph).convert("RGB"); B=Image.open(re).convert("RGB"); 
if B.size!=A.size: B=B.resize(A.size,Image.LANCZOS)
c=tuple(int(v) for v in (x0,y0,x1,y1)); a=A.crop(c); b=B.crop(c); s=(int(a.width*k),int(a.height*k)); a=a.resize(s,Image.LANCZOS); b=b.resize(s,Image.LANCZOS)
g=np.asarray(b.convert("L"),float); g=N.gaussian_filter(g,1.2); m=np.hypot(N.sobel(g,0),N.sobel(g,1)); th=np.percentile(m,94); e=(m>max(th,30))
# amincir
mx=N.maximum_filter(m,3); e&=(m>=mx*.98); o=np.asarray(a).copy(); o[e]=(0,255,60)
W=Image.new("RGB",(s[0]*3+16,s[1]),"white"); W.paste(a,(0,0)); W.paste(Image.fromarray(o),(s[0]+8,0)); W.paste(b,(2*s[0]+16,0)); W.save(so,quality=92); print(W.size)
