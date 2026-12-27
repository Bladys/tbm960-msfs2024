# -*- coding: utf-8 -*-
"""Vue arriere de la fonderie : silhouette d'un cylindre r 1,82 (fut) et contours du talon, avec les deux calages (v1 en jaune, v2 en vert)."""
import sys, os, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import numpy as np, rayons as Ry
from PIL import Image
from tracef import VueF
D = os.path.dirname(H) + "/ref/"
def charge(n): J = json.load(open(D + n)); Ry.F0 = J["f"]; Ry.CAMS = {k: (np.array(q["R"]), np.array(q["C"])) for k, q in J["cams"].items()}
def silhouette(k, r, y0, y1):
    C = Ry.CAMS[k][1]; a = np.arctan2(C[0], C[2]); d = np.hypot(C[0], C[2]); b = np.arccos(r / d); return [[(r * np.sin(a + s * b), y, r * np.cos(a + s * b)) for y in (y0, y1)] for s in (1, -1)]
out = []
for k, c, l, rot in (("R", (0, 18.6, -1.8), 1700, 90), ("F", (0, 18.6, 1.8), 1700, -90)):
    charge("cams_fonderie.json"); V = VueF(k, 4.0); q = V.px([c])[0]; box = (int(q[0] - l / 2), int(q[1] - l / 2), int(q[0] + l / 2), int(q[1] + l / 2)); brut = V.im.crop(box)
    for n, coul in (("cams_fonderie_v1.json", (255, 210, 0)), ("cams_fonderie.json", (0, 255, 60))):
        charge(n)
        for r, y0, y1 in ((1.82, 18.0, 21.0), (2.05, 16.0, 16.8), (2.45, 14.44, 15.2), (2.6, 14.44, 15.2)):
            for L in silhouette(k, r, y0, y1): V.ligne(L, coul, 4)
        for x in (.43, -.43): V.ligne([(x, 15.9, -2.9), (x, 18.62, -2.9)], coul, 3)
        V.ligne([(2.55, 14.6, -.72), (2.55, 16.47, -.72)], coul, 4)
    out += [brut.rotate(rot, expand=True).resize((950, 950)), V.im.crop(box).rotate(rot, expand=True).resize((950, 950))]
w = Image.new("RGB", (2 * 956, 2 * 956))
for i, im in enumerate(out): w.paste(im, ((i % 2) * 956, (i // 2) * 956))
w.save(D + "w38.jpg", quality=91); print(w.size)
