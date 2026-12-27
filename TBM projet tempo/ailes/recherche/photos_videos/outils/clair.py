# clair.py src dst x0 y0 x1 y1 zoom gamma : crop, brighten shadows with gamma + autocontrast (view aid only)
import sys
from PIL import Image, ImageOps
import numpy as np
s,d=sys.argv[1:3]; b=list(map(int,sys.argv[3:7])); z=float(sys.argv[7]); g=float(sys.argv[8])
im=Image.open(s).convert('RGB').crop(b); W,H=im.size; im=im.resize((int(W*z),int(H*z)),Image.LANCZOS)
a=(np.asarray(im)/255.)**(1/g); im=Image.fromarray((a*255).astype('uint8')); im=ImageOps.autocontrast(im,cutoff=(0.5,2)); im.save(d,quality=92); print(im.size)
