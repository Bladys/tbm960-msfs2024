import sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
im=Image.open(sys.argv[1]).convert("RGBA"); a=np.asarray(im.split()[-1]); m=a>128
print(im.size); ys,xs=np.nonzero(m); print("bbox x",xs.min(),xs.max(),"y",ys.min(),ys.max())
# profile along both axes
W=m.sum(0); H=m.sum(1)
print("col extents (x: ymin ymax)");
for x in range(xs.min(),xs.max()+1,max(1,(xs.max()-xs.min())//60)):
    c=np.nonzero(m[:,x])[0]; print(x,c.min(),c.max(),len(c),end=" | ")
print()
for y in range(ys.min(),ys.max()+1,max(1,(ys.max()-ys.min())//40)):
    c=np.nonzero(m[y])[0]; print(y,c.min(),c.max(),len(c),end=" | ")
