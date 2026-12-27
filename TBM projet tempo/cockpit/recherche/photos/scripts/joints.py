# profil de luminance en travers d'un joint : joints.py <image> h|v  x0 y0 x1 y1   (repères en pixels de l'image d'origine)
import sys
import numpy as np
from PIL import Image
im = Image.open(sys.argv[1]).convert("L")
for i in range(2, len(sys.argv), 5):
    s, x0, y0, x1, y1 = sys.argv[i], *[int(v) for v in sys.argv[i+1:i+5]]
    a = np.asarray(im.crop((x0, y0, x1, y1)), dtype=float)
    p = a.mean(0) if s == "h" else a.mean(1)
    o = x0 if s == "h" else y0
    print("--", s, x0, y0, x1, y1)
    print(" ".join("%d:%d" % (o + j, round(v)) for j, v in enumerate(p)))
