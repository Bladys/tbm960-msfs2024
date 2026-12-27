import sys
from PIL import Image
import numpy as np
im=Image.open(sys.argv[1]).convert("L"); a=np.asarray(im).astype(float)
print(im.size)
# background white: find extents of dark pixels per column / row
m=a<235
ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]
print("bbox x",xs[0],xs[-1]," y",ys[0],ys[-1])
H,W=a.shape
for y in list(range(int(ys[0]),int(ys[-1]),80)):
    r=np.where(m[y])[0]
    if len(r): 
        # list of runs
        br=np.where(np.diff(r)>3)[0]
        st=np.r_[r[0],r[br+1]]; en=np.r_[r[br],r[-1]]
        print(y,[(int(s),int(e)) for s,e in zip(st,en) if e-s>4][:8])
