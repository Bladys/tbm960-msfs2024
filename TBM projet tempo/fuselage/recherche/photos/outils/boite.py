# usage: boite.py src seuil   -> bounding box of pixels darker than threshold, and column/row profiles
import sys
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
im=Image.open(sys.argv[1]); print(im.size, im.mode)
if im.mode in("RGBA","LA"):
    a=np.asarray(im.split()[-1]); m=a>128
else:
    g=np.asarray(im.convert("L")).astype(int); m=g<int(sys.argv[2])
ys,xs=np.nonzero(m); print("bbox",xs.min(),ys.min(),xs.max(),ys.max(),"w",xs.max()-xs.min()+1,"h",ys.max()-ys.min()+1)
