# -*- coding: utf-8 -*-
"""Lignes de couture et bords roules des garnitures hautes, pour relief_parois.py : python lignes_parois.py  ->  coutures.json a cote de ce fichier (sans Blender). A relancer si un joint ou une trappe change."""
import sys, os, json, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); import sans_blender
import pieces_fus_cabine_parois as M
L = []; dense = lambda Q: np.concatenate([p + (q - p) * (np.arange(n) / n)[:, None] for p, q in zip(Q, np.roll(Q, -1, 0)) for n in [max(1, int(np.ceil(np.abs(q - p).max() / .5)))]])
def panneau(A, f, nu, C, trous=(), *a, **k):
    for K in trous: K = dense(np.asarray(K, float)); P = f(K, np.zeros(len(K))); L.append(dict(genre="bord", P=np.round(np.vstack([P, P[:1]]), 4).tolist()))
    return []
M.panneau = panneau; M.rayures = lambda *a, **k: None; _, _, JO, CO = M.garnitures()
for f, nu, a0, b, h in CO: a = np.array([a0]); u = np.linspace(float(b(a)[0]), float(h(a)[0]), 60); L.append(dict(genre="point", P=np.round(f(np.stack([u, np.full(60, a0)], 1), np.zeros(60)), 4).tolist()))
json.dump(L, open(os.path.join(ICI, "coutures.json"), "w")); print("lignes : %d bords, %d surpiqures" % tuple(sum(l["genre"] == g for l in L) for g in ("bord", "point")))
