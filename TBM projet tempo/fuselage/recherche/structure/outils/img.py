# convertit / recadre une image gardee par WebFetch : img.py src dst [x0 y0 x1 y1 echelle]
import sys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src)
print(im.size, im.mode)
im = im.convert("RGB")
if len(sys.argv) > 3:
    x0,y0,x1,y1 = [float(v) for v in sys.argv[3:7]]
    if max(x0,y0,x1,y1) <= 1.0:
        x0*=im.width; x1*=im.width; y0*=im.height; y1*=im.height
    im = im.crop((int(x0),int(y0),int(x1),int(y1)))
    if len(sys.argv) > 7:
        k = float(sys.argv[7]); im = im.resize((int(im.width*k), int(im.height*k)), Image.LANCZOS)
im.save(dst)
print(im.size)
