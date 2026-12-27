"""importe le module hors de Blender (bpy et mathutils remplaces par des coquilles vides) pour verifier des contours"""
import sys, types
from unittest.mock import MagicMock
CO, FD = sys.argv[1], sys.argv[2]
sys.path[:0] = [CO, FD]
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree", "mathutils.kdtree"): sys.modules[m] = MagicMock()
import numpy as np
import pieces_aile_peau as M, cotes_aile as G, tolerie as T
from PIL import Image, ImageDraw
def dessin(Cs, f, k=None, w=1500):
    A = np.concatenate([np.asarray(c, float) for c in Cs]); a, b = A.min(0) - .3, A.max(0) + .3; k = k or min(w / (b - a)[0], 1100 / (b - a)[1]); im = Image.new("RGB", (int((b - a)[0] * k), int((b - a)[1] * k)), "white"); d = ImageDraw.Draw(im); col = ["black", "red", "blue", "green", "orange", "purple"]
    for i, c in enumerate(Cs):
        q = [((x - a[0]) * k, im.height - (y - a[1]) * k) for x, y in c]; d.line(q + q[:1], fill=col[i % 6], width=2)
        for j, (x, y) in enumerate(q): d.ellipse([x - 3, y - 3, x + 3, y + 3], outline=col[i % 6]); d.text((x + 4, y + 2), str(j), fill=col[i % 6])
    im.save(f)
def croise(C):
    C = np.asarray(C, float); n = len(C); R = []
    for i in range(n):
        p, q = C[i], C[(i + 1) % n]
        for j in range(i + 2, n):
            if (j + 1) % n == i: continue
            r, s = C[j], C[(j + 1) % n]; o = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if o(p, q, r) * o(p, q, s) < 0 and o(r, s, p) * o(r, s, q) < 0: R.append((i, j))
    return R
