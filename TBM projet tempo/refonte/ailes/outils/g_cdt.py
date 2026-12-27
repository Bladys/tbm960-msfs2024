# -*- coding: utf-8 -*-
import os, sys
os.environ["FAMILLE"] = "aile"; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier", "commun")); import chemin
import numpy as np, pieces_aile_peau as Q, cotes_aile as G, tolerie as T
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
B = G.BOUCHON
C2, t2, ar = Q.grille(Q.contour_extrados(), [Q.ligne(Q.trou_spoiler() + Q.trou_spoiler()[:1], "h", 4.0)[:-1], Q.rond(B["x"], B["a"], "h", B["trou"], 48)], Q.RANGS_H, Q.COLS_H, "h", {1: Q.rond(B["x"], B["a"], "h", B["trou"] + .62, 24)}, G.X_JOINT_PEAU)
for n, l in enumerate(ar):
    d = np.linalg.norm(l - [-206.2, -5.7961], axis=1); k = int(d.argmin())
    if d[k] < .6: print("ligne", n, "noeud", k, "/", len(l), l[max(0, k - 1):k + 2].tolist())
for eps in (1e-7, 1e-5, 1e-3):
    for kk in (5.0, 1.0):
        P = [T.direct(C2)] + [T.direct(t)[::-1] for t in t2]; E = []; o = 0; L = P + ar
        for i, l in enumerate(L): n = len(l); E += [(o + a, o + (a + 1) % n) for a in range(n if i < len(P) else n - 1)]; o += n
        A = np.concatenate(L); r = delaunay_2d_cdt([Vector((float(x), float(y * kk))) for x, y in A], E, [], 0, eps, True); V = np.array([(v[0], v[1] / kk) for v in r[0]]); ori = r[3]; vide = [i for i, q in enumerate(ori) if not q]; print("eps", eps, "k", kk, "entrees", len(A), "sorties", len(V), "sommets ajoutes", len(vide), np.round(V[vide[:6]], 5).tolist())
