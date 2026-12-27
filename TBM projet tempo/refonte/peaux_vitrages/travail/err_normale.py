# -*- coding: utf-8 -*-
"""erreur du reflet : normale interpolee au centre des quadrangles et au milieu des aretes, contre la normale exacte de la nappe. python err_normale.py <src> <pans> [seuil deg]"""
import sys, os
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry", "formes"): sys.modules[m] = MagicMock()
SF = sys.argv[1]; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "neuf"), SF, os.path.dirname(SF)]; import numpy as np
import pieces_fus_karman as K
CAP = {}; K.coque = lambda nom, L, *a, **k: CAP.__setitem__(nom, L)
K.pan_plan = lambda *a, **k: dict(P=np.zeros((0, 3)), N=np.zeros((0, 3)), F=[], UV=np.zeros((0, 2)), fin=[], TS=None); K.contour_oxy = lambda *a, **k: None
sl = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5
for f in sys.argv[2].split(","): fn = getattr(K, "carenage_" + f); fn(1) if f in ("avant", "dessous") else fn()
for nom, L in CAP.items():
    for i, b in enumerate(L):
        if b.get("TS") is None or not len(b["F"]): continue
        T, S_, P, N = b["TS"][:, 0], b["TS"][:, 1], b["P"], b["N"]; Q = np.array([list(f) if len(f) == 4 else list(f) + [f[-1]] for f in b["F"]]); R = []
        for co in ((0, 1, 2, 3), (0, 1), (1, 2), (2, 3), (3, 0)):
            q = Q[:, co]; t, s = T[q].mean(1), S_[q].mean(1); n = N[q].mean(1); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); e = K.normale(t, s); R.append(np.degrees(np.arccos(np.clip((n * e).sum(1), -1, 1))))
        r = np.max(R, 0); p = P[Q].mean(1); k = np.argsort(-r)[:400]; k = k[r[k] > sl]; g = {}
        for j in k: g.setdefault(tuple(np.round(p[j] / 4).astype(int)), []).append(j)
        print("%-24s %d quads %4d erreur p50 %.2f p95 %.2f max %.2f" % (nom, i, len(Q), np.median(r), np.percentile(r, 95), r.max())); print("      ", " ; ".join("x %.0f y %.0f a %.0f : %d, %.1f deg" % (*p[v].mean(0), len(v), r[v].max()) for v in sorted(g.values(), key=lambda v: -r[v].max())[:8]))
# regularite de la nappe elle-meme : seconde difference des normales, colonnes proches de la peau
t = np.arange(-232, -150, .5)
for f in (.05, .15, .3, .5, .7, .9):
    s_ = K.s_de_arc(t, K.longueurs(t)[:, 5] * f); n = K.normale(t, s_); d = np.degrees(np.linalg.norm(n[2:] - 2 * n[1:-1] + n[:-2], axis=1)); j = np.argsort(-d)[:5]; print("arc %.2f seconde difference max %.2f deg en a %s" % (f, d.max(), np.round(t[1:-1][j], 1)))
