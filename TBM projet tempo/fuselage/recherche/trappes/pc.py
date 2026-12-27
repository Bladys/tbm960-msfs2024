# pc.py in out x0 y0 x1 y1 [scale]   (pixels of the original)
import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
im=Image.open(sys.argv[1]).convert("RGB")
x0,y0,x1,y1=[int(float(v)) for v in sys.argv[3:7]]
s=float(sys.argv[7]) if len(sys.argv)>7 else 1.0
c=im.crop((x0,y0,x1,y1))
if s!=1.0: c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS)
c.save(sys.argv[2],quality=93)
print(im.size,'->',c.size)
