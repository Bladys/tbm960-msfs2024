import sys
import numpy as np
from PIL import Image
T = sys.argv[1]
for s in sys.argv[2:]:
    q = s.split(","); n = q[0]; k = float(q[1]) if len(q) > 1 else 3.0; e = float(q[2]) if len(q) > 2 else 1.4; b = [int(x) for x in q[3].split(":")] if len(q) > 3 and q[3] else None; r = float(q[4]) if len(q) > 4 else 1.0; o = q[5] if len(q) > 5 else "c_" + n
    im = Image.open(T + "/" + n + ".png").convert("RGB")
    if b: im = im.crop(b)
    a = np.asarray(im).astype(float) / 255; a = np.clip(a * k, 0, 1) ** (1 / e); im = Image.fromarray((a * 255).astype("uint8"))
    if r != 1: im = im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)
    im.save(T + "/" + o + ".jpg", quality=90)
