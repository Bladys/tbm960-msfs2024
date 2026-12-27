# -*- coding: utf-8 -*-
"""planche des hublots vus sur les photos en grand. python hub_photo.py <src fuselage> <sortie.jpg> <photo cle> <fichier> <hublots separes par ,> [marge]"""
import sys, json, os
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry"): sys.modules[m] = MagicMock()
SF, out, cle, fic, noms = sys.argv[1:6]; marge = float(sys.argv[6]) if len(sys.argv) > 6 else 3.0
sys.path.insert(0, SF); sys.path.insert(0, os.path.dirname(SF)); import numpy as np, cotes_fuselage as F
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS = None
c = json.load(open(SF + "/photos_fus.json", encoding="utf-8"))["cameras"][cle]; R, pos, f, k1, w, h = (np.array(c["R"]), np.array(c["pos"]), c["f"], c["k1"], c["w"], c["h"])
def proj(P): q = (np.asarray(P, float) - pos) @ R.T; z = np.abs(q[:, 2]); x, y = q[:, 0] / z, q[:, 1] / z; r = x * x + y * y; return np.stack([w / 2 + f * x * (1 + k1 * r), h / 2 + f * y * (1 + k1 * r)], 1)
im = Image.open(fic).convert("RGB"); e = im.width / w; L = []
for n in noms.split(","):
    k, C = F.contour(n); q = proj(k.point(C)) * e; a, b = q.min(0), q.max(0); m = marge / 11 * (b - a); a, b = a - m, b + m; z = im.crop(tuple(int(v) for v in (*a, *b))); s = 900 / z.height; z = z.resize((int(z.width * s), 900), Image.LANCZOS); L.append(z); print(n, "pixels par mm", round(float(np.linalg.norm(q[1:] - q[:-1], axis=1).sum() / (np.linalg.norm(np.diff(k.point(C), axis=0), axis=1).sum() * 25.4)), 2), "agrandi", round(s, 2))
o = Image.new("RGB", (sum(z.width for z in L) + 10 * len(L), 900)); x = 0
for z in L: o.paste(z, (x, 0)); x += z.width + 10
o.save(out, quality=92); print(out, o.size)
