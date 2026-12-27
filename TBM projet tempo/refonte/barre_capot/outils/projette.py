# -*- coding: utf-8 -*-
"""Projette des points du modele (x, y, s en pouces) dans une image de la video du vrai 960, avec la camera calee."""
import json, os
import numpy as np
from PIL import Image, ImageDraw
T = "H:/TBM 980/TBM 960/TBM projet tempo"; VD = T + "/refonte/outils/video_moteur"; Q = json.load(open(VD + "/cameras.json", encoding="utf8"))


def projette(n, P):
    """P : (n, 3) en (x, y, s). Rend les pixels dans l'image v<n>.png et la distance a la camera en pouces."""
    v = Q["vues"][n]; c = Q["cameras"][v["cam"]]; P = np.atleast_2d(np.asarray(P, float)); W = np.stack([P[:, 0], P[:, 1], -(3.85 + (P[:, 2] - 31.6) / .967 + 31.53)], 1)      # station de la video etiree, comme dans moteur/travail/base.py (etire)
    X = (W - np.array(c["C"])) @ np.array(c["R"]).T; a = X[:, :2] / X[:, 2:]; d = a.copy()
    for _ in range(12): d = a / (1 - c["k1"] * (d ** 2).sum(1))[:, None]
    px = d * c["f"] + [c["cx"], c["cy"]]; return (px - [v["x0"], v["y0"]]) * v["k"], X[:, 2]


def echelle(n, p):
    """pixels par pouce au point p, dans l'image v<n>.png."""
    v = Q["vues"][n]; c = Q["cameras"][v["cam"]]; return c["f"] * v["k"] / float(projette(n, [p])[1][0])


def decoupe(n, cadre, sortie, zoom=3.0, traits=(), points=()):
    """decoupe agrandie, avec des lignes du modele : traits = [(points xyz, couleur, largeur)]."""
    im = Image.open(VD + "/v%s.png" % n).convert("RGB").crop(cadre); im = im.resize((int(im.size[0] * zoom), int(im.size[1] * zoom)), Image.LANCZOS); d = ImageDraw.Draw(im)
    for P, col, l in traits:
        p, _ = projette(n, P); p = (p - [cadre[0], cadre[1]]) * zoom; d.line([tuple(x) for x in p], fill=col, width=l)
    for P, col in points:
        p, _ = projette(n, [P]); x, y = (p[0] - [cadre[0], cadre[1]]) * zoom; d.ellipse([x - 4, y - 4, x + 4, y + 4], outline=col, width=2)
    im.save(sortie, quality=92); return im.size


if __name__ == "__main__":
    for n in Q["vues"]:
        p, z = projette(n, [(20.60, 10.23, 65.09), (20.72, 9.28, 66.30)]); print(n, p.round(0).tolist(), "a %.0f in, %.1f px par pouce" % (z[0], echelle(n, (20.6, 10.23, 65.09))))
