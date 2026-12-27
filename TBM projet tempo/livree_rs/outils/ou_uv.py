# -*- coding: utf-8 -*-
"""Pour un point (a, y) d'un flanc : texture et texel qui le portent. Decoupe 1:1 des trois cartes autour."""
import sys
import numpy as np
from PIL import Image
import avion as A, rendu as R, carte as K


def trouve(L, M, c, a, y):
    """triangle vu de cote le plus proche de (a, y) : par barycentre"""
    s = 1 if c == "g" else -1; P = L.P; ok = (P[:, :, 0].mean(1) * s > 0); t = np.array([a, y]); q = P[:, :, [2, 1]]; d1, d2, d3 = [(q[:, (i + 1) % 3, 0] - q[:, i, 0]) * (t[1] - q[:, i, 1]) - (q[:, (i + 1) % 3, 1] - q[:, i, 1]) * (t[0] - q[:, i, 0]) for i in range(3)]; m = ok & (((d1 >= 0) & (d2 >= 0) & (d3 >= 0)) | ((d1 <= 0) & (d2 <= 0) & (d3 <= 0))); I = np.nonzero(m)[0]
    if len(I) == 0: return None
    x = np.abs(P[I, :, 0].mean(1)); i = I[np.argmax(x)]; A_ = np.c_[q[i].astype(float), np.ones(3)].T; w = np.linalg.lstsq(A_, np.r_[t, 1], rcond=None)[0]; return i, w @ L.UV[i]


if __name__ == "__main__":
    c, a, y, n = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]); L = A.complet(garde=K.garde, modules=("TBM960_CAPOT", "TBM960_FUSELAGE", "TBM960_TRAIN")); i, uv = trouve(L, None, c, a, y); g = L.groupes[L.g[i]]; print(g["noeud"], g["alb"], uv * 4096); T = []
    for k in ("alb", "comp", "norm"):
        x = Image.open((R.NOIR if k != "norm" else R.TEX) + "/" + g[k]).convert("RGB"); f = x.size[0] / 4096; u, v = uv * 4096 * f; h = n * f / 2; j = x.crop((round(u - h), round(v - h), round(u + h), round(v + h))).resize((620, 620), Image.NEAREST)
        if k == "alb": z = np.asarray(j).astype(float); print("albedo min max moy", z.min((0, 1)), z.max((0, 1)), z.mean((0, 1)).round(1)); z = np.clip(z * 4, 0, 255); T.append(z.astype(np.uint8))
        else: T.append(np.asarray(j)); print(k, np.asarray(j).reshape(-1, 3).min(0), np.asarray(j).reshape(-1, 3).max(0))
    Image.fromarray(np.concatenate(T, 1)).save(A.TRAVAIL + "/ou_%s.png" % (sys.argv[5] if len(sys.argv) > 5 else "x"))
