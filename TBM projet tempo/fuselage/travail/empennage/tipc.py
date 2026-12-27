# tipc.py [trois=1] vue ... : p_<vue>.jpg a gauche (contours du rendu en vert), rendu a droite -> ref/q4.jpg
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
L=[]
for v in [a for a in sys.argv[1:] if "=" not in a]:
    p=Image.open("ref/p_%s.jpg"%v).convert("RGB"); r=Image.open("vues/r_%s.png"%v).convert("RGB").resize(p.size,Image.LANCZOS); g=np.asarray(r).astype(float).mean(-1); g=gaussian_filter(g,.8); e=np.hypot(*np.gradient(g)); m=e>max(4,np.percentile(e,95)); a=np.asarray(p).copy(); a[m]=(.35*a[m]+.65*np.array([0,255,60])).astype(np.uint8); L.append((p if "trois=1" in sys.argv else Image.fromarray(a),r))
o=Image.new("RGB",(2005,sum(a.height+5 for a,_ in L))); y=0
for a,b in L: o.paste(a,(0,y)); o.paste(b,(1005,y)); y+=a.height+5
o.save("ref/q4.jpg",quality=90); print(o.size)
