# -*- coding: utf-8 -*-
"""Superpose la forme calee aux photos (silhouettes et fils de maille)."""
import sys, json; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src")
from cale_volant import *
from PIL import Image, ImageDraw
from crop import FIC, Z
def voir(M, nom, fils=True, corr=None):
    B = {("D", 1): (1200, 1860, 2090, 2370), ("D", -1): (2930, 1860, 3800, 2370), ("E", 1): (1840, 1270, 3540, 2560), ("E", -1): (3850, 1840, 4600, 2550), ("A", 1): (1240, 1740, 2420, 2480), ("A", -1): (3650, 1780, 4880, 2520)}
    for (im, k), b in B.items():
        c = Image.open(FIC[im]).convert("RGB").crop(b); s = 1400 / c.size[0]; c = c.resize((1400, int(c.size[1] * s)), Image.LANCZOS); m = np.asarray(c).astype(float); c = Image.fromarray((np.clip(m / 255, 0, 1) ** .7 * 255).astype(np.uint8)); d = ImageDraw.Draw(c); f = lambda q: tuple(((np.asarray(q) - b[:2]) * s).tolist())
        if fils:
            for sx in (1, -1):
                q = pH(im, en_H(M * [sx, 1, 1], im, k)).reshape(M.shape[0], M.shape[1], 2)
                for i in range(0, M.shape[0], 5): d.line([f(p) for p in q[i]] + [f(q[i, 0])], fill=(0, 90, 160))
        Q, A_, B_, n = silh_i(M, im, k)
        for a, bb in zip(A_, B_): d.line([f(Q[a]), f(Q[bb])], fill=(255, 60, 0), width=2)
        for o in CT["%s%+d" % (im, k)]: x, y = f(o[:2]); d.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], outline=(0, 255, 0))
        c.save(Z + "%s_%s%+d.png" % (nom, im, k))
if __name__ == "__main__":
    j = json.load(open(V + "travail/forme_volant.json")); voir(FV.surf(np.array(j["C"]), np.array(j["R"]), np.array(j["ex"])), "f1")
