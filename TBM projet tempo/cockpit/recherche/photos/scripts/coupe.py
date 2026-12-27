# coupe.py entree sortie x0 y0 x1 y1 [largeur_max]   (coordonnées en fraction 0..1 ou en pixels)
import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
a = sys.argv
im = Image.open(a[1]).convert("RGB")
W, H = im.size
v = [float(x) for x in a[3:7]]
if max(v) <= 1.0: v = [v[0]*W, v[1]*H, v[2]*W, v[3]*H]
c = im.crop([int(round(x)) for x in v])
m = int(a[7]) if len(a) > 7 else 1600
if c.width > m: c = c.resize((m, int(c.height*m/c.width)), Image.LANCZOS)
elif c.width < m and len(a) > 8: c = c.resize((m, int(c.height*m/c.width)), Image.LANCZOS)
c.save(a[2], quality=90)
print(a[2], im.size, "->", c.size)
