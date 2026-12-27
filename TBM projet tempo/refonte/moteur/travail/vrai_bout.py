# -*- coding: utf-8 -*-
"""Ou tombe chaque bout libre dans les images du vrai 960, et ce qu'on y voit : nous a gauche, le vrai a droite, meme camera, meme cadre.
vrai_bout.py <sortie> <demi-cadre px zz> image@x,y,s@legende ..."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
from base import *
import base
def sv(s): return (s - 31.6) / .967 + 31.53
def zz(im, x, y, s):
    n = im[:3]; p, z = projette(n, V(x, y, sv(s))); x0, y0, k = base.ZZ[im] if im in base.ZZ else (0, 0, 1); return (p[0, 0] - x0) * k, (p[0, 1] - y0) * k, z[0]
if __name__ == "__main__":
    if sys.argv[1] == "ou":
        for q in sys.argv[2:]:
            x, y, s = [float(a) for a in q.split(",")]
            for im in ("874", "876", "877", "873", "865g", "865d", "906"):
                t = Image.open(T + "compartiment/zz%s.png" % im).size; u = zz(im, x, y, s); print(q, im, "%.0f %.0f" % u[:2], "dans" if 0 < u[0] < t[0] and 0 < u[1] < t[1] and u[2] > 0 else "hors", t)
    else:
        S = etire(ensemble(3.33, 0.0, ("CAPOT", "MOTEUR", "FUSELAGE", "TRAIN"))); d = float(sys.argv[2]); R = []
        for q in sys.argv[3:]:
            im, p, l = q.split("@"); u = zz(im, *[float(a) for a in p.split(",")]); b = (int(u[0] - 1.25 * d), int(u[1] - d), int(u[0] + 1.25 * d), int(u[1] + d)); k = 460 / (2 * d); A, _ = vue_video(S, im, b, k, None, True); B = photo(im, b, k); B = B.resize(A.size)
            for I in (A, B): D = ImageDraw.Draw(I); c = (A.width / 2, A.height / 2); D.ellipse((c[0] - 26, c[1] - 26, c[0] + 26, c[1] + 26), outline=(255, 0, 200), width=2)
            R.append((legende(A, "nous - " + l), legende(B, "vrai 960 - " + im + " s"))); print(q, flush=True)
        w, h = R[0][0].size; P = Image.new("RGB", (w * 2 + 6, h * len(R)))
        for i, (a, b) in enumerate(R): P.paste(a, (0, i * h)); P.paste(b, (w + 6, i * h))
        P.save(TR + sys.argv[1]); print(P.size)
