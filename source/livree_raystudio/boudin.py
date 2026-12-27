# -*- coding: utf-8 -*-
"""Bord arriere du boudin de degivrage de la derive et ligne de charniere, releves dans les textures : a en fonction de y, de chaque cote."""
import numpy as np
from PIL import Image
import avion as A, rendu as R, peintre as P, uvmap as U
alb = "TBM960_EMPENNAGE_ALBD.png"; T, N, UV, g = P.triangles(alb); n = 4096; C = U.remplit(UV, n); a = np.asarray(Image.open(R.NOIR + "/" + alb)).max(2); c = np.asarray(Image.open(R.NOIR + "/" + alb.replace("ALBD", "COMP"))); G = np.repeat(np.repeat(c[..., 1], 2, 0), 2, 1); nom = np.array([q["noeud"] for q in P._L.groupes])[g]
M, ok = P.affines(T, UV); yy, xx = np.nonzero(C >= 0); t = C[yy, xx]; u, v = (xx + .5) / n, (yy + .5) / n; p = u[:, None] * M[t, 0] + v[:, None] * M[t, 1] + M[t, 2]; fin = (p[:, 1] > 38) & (p[:, 1] < 85) & (np.abs(p[:, 0]) < 6); p, t, yy, xx = p[fin], t[fin], yy[fin], xx[fin]; gg, al = G[yy, xx], a[yy, xx]; nx = N[t].mean(1)[:, 0]
print("G sur la derive fixe :", np.unique(np.round(gg[nom[t] == "FUSELAGE_MESH"] / 5) * 5, return_counts=True))
for s in (1, -1):
    z = (nom[t] == "FUSELAGE_MESH") & (np.sign(p[:, 0]) == s) & (nx * s > .5); b = z & (gg > 93) & (al < 45); r = (np.sign(p[:, 0]) == s) & (nx * s > .5) & (nom[t] == "QUEUE_DIRECTION_MESH")
    print("gauche" if s > 0 else "droite")
    for y in range(40, 84, 4):
        k = b & (np.abs(p[:, 1] - y) < .25); q = z & (np.abs(p[:, 1] - y) < .25); w = r & (np.abs(p[:, 1] - y) < .25); d = np.sort(p[k, 2]); 
        print("  y %d : bord d'attaque a %.1f ; boudin %s ; derive fixe jusqu'a %.1f ; gouverne de %.1f a %.1f" % (y, p[q, 2].max() if q.any() else 0, "%.1f..%.1f (%d texels)" % (np.percentile(d, 99), np.percentile(d, 1), k.sum()) if k.any() else "-", p[q, 2].min() if q.any() else 0, p[w, 2].max() if w.any() else 0, p[w, 2].min() if w.any() else 0))
