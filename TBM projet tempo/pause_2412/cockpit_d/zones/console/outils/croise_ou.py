# -*- coding: utf-8 -*-
"""croise_ou.py A B angle [levee] : points de croisement dans le repere de la manette (u, hauteur au-dessus des levres, z)"""
import sys, json, numpy as np
from heurts import *
from cotes import *
from fixes import D_LEV
P = lit(0); L = json.load(open(ICI_ + "sortie/mouvements.json", encoding="utf-8")); g = lambda n, ge: next(m for m in L if m["noeud"] == n and m["genre"] == ge)
A, B, d = sys.argv[1], sys.argv[2], float(sys.argv[3]); W = mvt(g("CON_001", "rotation"), d); V = {}
for k in (A, B):
    M = [W] if k in ("CON_001", "CON_002", "CON_003", "CON_004") else [mvt(g("CON_001_TOILE", "rotation"), max(d, -8.2))] if k == "CON_001_TOILE" else []
    if k == "CON_002" and len(sys.argv) > 4: M = [mvt(g("CON_002", "translation"), float(sys.argv[4])), W]
    V[k] = (bouge(P[k][0], *M) if M else P[k][0], P[k][1])
X = croise(*V[A], *V[B]); print(len(X))
if len(X):
    q = app(np.linalg.inv(m_levier(TH_IDLE - d)), X / MM); r = np.hypot(q[:, 1], q[:, 2]); h = r - (RA - D_LEV(np.maximum(np.abs(q[:, 0]), .5)))
    for a in sorted(zip(q[:, 0].round(2), h.round(2), q[:, 2].round(2)))[:40]: print(tuple(map(float, a)))
