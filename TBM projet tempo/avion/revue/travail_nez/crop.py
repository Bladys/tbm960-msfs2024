import sys
from PIL import Image
# crop.py image x0,y0,x1,y1 facteur sortie
im=Image.open(sys.argv[1]).convert("RGB"); b=tuple(int(v) for v in sys.argv[2].split(",")); k=float(sys.argv[3])
c=im.crop(b); c=c.resize((int(c.width*k),int(c.height*k)),Image.LANCZOS); c.save(sys.argv[4],quality=92); print(c.size)
