# -*- coding: utf-8 -*-
import numpy as np
from PIL import Image, ImageDraw
from mire import lu, CR
from plans import CAMS, plan, lit, H, Pinv
from duo import proj
print({k: CR[k] for k in ("x5", "x6")})
im, q = lu("x5", 290, 700); print(im, q, lu("x5", 570, 700)[1], lu("x5", 470, 198)[1])
D = Image.open("dash.jpg").convert("RGB"); c = CAMS["D"]
def px(x, y): return proj(c, Pinv([x, y, -113.12 + .1078 * (y - 13.52)])[0])[0]
a, b = px(22.3, 17.2), px(19.0, 8.8); x0, y0, x1, y1 = int(min(a[0], b[0])), int(min(a[1], b[1])), int(max(a[0], b[0])), int(max(a[1], b[1])); print(x0, y0, x1, y1)
k = 4 if x1 - x0 < 300 else 2; I = D.crop((x0, y0, x1, y1)).resize(((x1 - x0) * k, (y1 - y0) * k), Image.LANCZOS); d = ImageDraw.Draw(I)
for y in np.arange(9, 17.1, .5):
    u, v = px(20.5, y); Y = (v - y0) * k; d.line([(0, Y), (24 if y % 1 else 50, Y)], fill=(255, 255, 0)); d.text((54, Y - 6), "%.1f" % y, fill=(255, 255, 0))
I.save("z/plaque_D.png"); print(I.size)
