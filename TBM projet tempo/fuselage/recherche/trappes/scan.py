import sys
from PIL import Image
import numpy as np
im=np.array(Image.open(sys.argv[1]).convert("L"))
print(im.shape)
mode=sys.argv[2]; k=int(sys.argv[3])
line = im[k,:] if mode=="row" else im[:,k]
dark = line<128
runs=[];s=None
for i,d in enumerate(dark):
    if d and s is None: s=i
    if not d and s is not None: runs.append((s,i-1)); s=None
print(runs)
