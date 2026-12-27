# recadre et agrandit une zone d'une photo de reference : recadre.py <image> <sortie> x0 y0 x1 y1 [largeur]
import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
a = sys.argv; im = Image.open(a[1]).convert("RGB")
if len(a) > 3:
    x0, y0, x1, y1 = (float(v) for v in a[3:7]); W, H = im.size
    if max(x0, y0, x1, y1) <= 1.0: x0, x1, y0, y1 = x0 * W, x1 * W, y0 * H, y1 * H
    im = im.crop((int(x0), int(y0), int(x1), int(y1)))
L = int(a[7]) if len(a) > 7 else 1600
im = im.resize((L, max(1, round(im.height * L / im.width))), Image.LANCZOS); im.save(a[2]); print(im.size)
