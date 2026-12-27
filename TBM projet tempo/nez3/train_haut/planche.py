"""planche.py <sortie.jpg> <zone x0,y0,x1,y1> <hauteur px> <gamma> image1 image2 ... : memes zones cote a cote (images au cadrage 1172x938)"""
import sys, numpy as np
from PIL import Image
out, z, h, g = sys.argv[1], [float(v) for v in sys.argv[2].split(",")], int(sys.argv[3]), float(sys.argv[4]); L = []
for f in sys.argv[5:]:
    k = 1.0
    if "@" in f: f, k = f.split("@"); k = float(k)
    im = Image.open(f).convert("RGB"); s = im.size[0] / 1172; c = im.crop([int(v * s) for v in z]); c = c.resize((int(h * c.size[0] / c.size[1]), h), Image.LANCZOS); a = np.asarray(c) / 255.; L.append(Image.fromarray((255 * np.clip(a * k, 0, 1) ** g).astype("uint8")))
o = Image.new("RGB", (sum(i.size[0] for i in L) + 8 * (len(L) - 1), h), (255, 0, 255)); x = 0
for i in L: o.paste(i, (x, 0)); x += i.size[0] + 8
o.save(out, quality=93); print(out, o.size)
