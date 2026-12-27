import sys
from PIL import Image, ImageEnhance, ImageOps
import numpy as np
src, x0,y0,x1,y1, scale, gamma, out = sys.argv[1], *map(int, sys.argv[2:6]), float(sys.argv[6]), float(sys.argv[7]), sys.argv[8]
im = Image.open(src).convert('RGB')
print(im.size)
c = im.crop((x0,y0,x1,y1))
c = c.resize((int(c.width*scale), int(c.height*scale)), Image.LANCZOS)
a = np.asarray(c).astype(float)/255
a = a**(1/gamma)
c = Image.fromarray((np.clip(a,0,1)*255).astype('uint8'))
c.save(out, quality=95)
print(c.size)
