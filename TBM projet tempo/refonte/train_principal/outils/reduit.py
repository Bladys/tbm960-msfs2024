# reduit.py <image> <sortie> [taille] [x0,y0,x1,y1 en pixels] : image reduite ou morceau agrandi, pour la regarder
import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
im = Image.open(sys.argv[1]).convert("RGB"); t = int(sys.argv[3]) if len(sys.argv) > 3 else 1400
if len(sys.argv) > 4: im = im.crop(tuple(int(float(v)) for v in sys.argv[4].split(",")))
k = t / max(im.size); im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS if k < 1 else Image.BICUBIC).save(sys.argv[2]); print(im.size)
