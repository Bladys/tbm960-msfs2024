# -*- coding: utf-8 -*-
import os, sys
os.environ["FAMILLE"] = "aile"; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "atelier", "commun")); import chemin
import numpy as np, pieces_aile_peau as Q, cotes_aile as G
B = G.BOUCHON
for face, C, tr, R, K, cad, cp in (("h", Q.contour_extrados(), [Q.ligne(Q.trou_spoiler() + Q.trou_spoiler()[:1], "h", 4.0)[:-1], Q.rond(B["x"], B["a"], "h", B["trou"], 48)], Q.RANGS_H, Q.COLS_H, {1: Q.rond(B["x"], B["a"], "h", B["trou"] + .62, 24)}, G.X_JOINT_PEAU), ("b", Q.contour_intrados(), [Q.ligne(G.OUVERTURE_TRAIN + G.OUVERTURE_TRAIN[:1], "b", 2.5)[:-1]], Q.RANGS_B, Q.COLS_B, {}, 109.0)):
    print(face, "rangs", np.round(R, 4).tolist()); C2, t2, ar = Q.grille(C, tr, R, K, face, cad, cp); print("contour", len(C), "->", len(C2), "trous", [len(t) for t in tr], [len(t) for t in t2], "lignes", len(ar), "noeuds", sum(map(len, ar)))
    for x in (50, 90, 140, 200, 228): f0, f1 = (Q.av_h, G.LEVRE) if face == "h" else (Q.av_b, G.LEVRE_B); v = [Q.v_de(lambda y, r=r: Q.a_rang(r, y, face), x, face) for r in [0] + R.tolist() + [1]]; print("  x", x, "v rangs", np.round(v, 2).tolist())
    P = np.concatenate(ar); d = np.linalg.norm(P[:, None] - P[None], axis=2); i, j = np.nonzero((d > 1e-9) & (d < .1)); print("  noeuds presque confondus", len(i) // 2, [(np.round(P[a], 5).tolist(), np.round(P[b], 5).tolist()) for a, b in zip(i, j) if a < b][:6])
