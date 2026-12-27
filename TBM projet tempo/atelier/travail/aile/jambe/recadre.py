# recadre et agrandit : python recadre.py source x0 y0 x1 y1 zoom sortie
import sys
from PIL import Image, ImageEnhance
Image.MAX_IMAGE_PIXELS=None
s,x0,y0,x1,y1,z,o=sys.argv[1:8]
im=Image.open(s).convert("RGB").crop((int(x0),int(y0),int(x1),int(y1))); z=float(z)
im=im.resize((int(im.width*z),int(im.height*z)),Image.LANCZOS)
if len(sys.argv)>8: im=ImageEnhance.Brightness(im).enhance(float(sys.argv[8]))
im.save(o); print(o,im.size)
