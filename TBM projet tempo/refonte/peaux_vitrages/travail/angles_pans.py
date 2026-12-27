# -*- coding: utf-8 -*-
"""grilles des carenages du karman (sans Blender) : angles entre normales voisines, tailles, planeite des quadrangles, triangles.   python angles_pans.py <src fuselage>"""
import sys, os
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry", "formes"): sys.modules[m] = MagicMock()
SF = sys.argv[1]; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "neuf"), SF, os.path.dirname(SF)]; import numpy as np
import pieces_fus_karman as K
CAP = {}; K.coque = lambda nom, L, *a, **k: CAP.__setitem__(nom, L)
K.pan_plan = lambda *a, **k: dict(P=np.zeros((0, 3)), N=np.zeros((0, 3)), F=[], UV=np.zeros((0, 2)), fin=[], TS=None); K.contour_oxy = lambda *a, **k: None
seul = sys.argv[2].split(",") if len(sys.argv) > 2 else ["avant", "dessous", "arriere_g", "coin", "arriere_d"]; tot = 0
for f in seul: fn = getattr(K, "carenage_" + f); fn(1) if f in ("avant", "dessous") else fn()
an = lambda a, b: np.degrees(np.arccos(np.clip((a * b).sum(-1), -1, 1)))
for nom, L in CAP.items():
    for i, b in enumerate(L):
        if not len(b["F"]): continue
        Q = np.array([f for f in b["F"] if len(f) == 4]); P, N = b["P"], b["N"]; e = [np.linalg.norm(P[Q[:, k]] - P[Q[:, (k + 1) % 4]], axis=1) for k in range(4)]; ok = np.minimum.reduce(e) > .004; Q = Q[ok]; e = [x[ok] for x in e]; A = [an(N[Q[:, k]], N[Q[:, (k + 1) % 4]]) for k in range(4)]; tot += 2 * len(b["F"])
        g = np.cross(P[Q[:, 1]] - P[Q[:, 0]], P[Q[:, 2]] - P[Q[:, 0]]); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9); pl = np.abs(((P[Q[:, 3]] - P[Q[:, 0]]) * g).sum(1)) * 25.4
        s = lambda x: "p50 %4.1f p95 %4.1f max %4.1f" % (np.median(x), np.percentile(x, 95), x.max()); a0, a1 = np.maximum(A[0], A[2]), np.maximum(A[1], A[3]); l0, l1 = .5 * (e[0] + e[2]) * 25.4, .5 * (e[1] + e[3]) * 25.4; j = int(np.maximum(a0, a1).argmax()); c = P[Q[j]].mean(0)
        print("%-28s %d  %4d quads | degres le long %s | en travers %s | mm %s x %s | gauche %s mm | pire en %s" % (nom, i, len(b["F"]), s(a0), s(a1), s(l0), s(l1), s(pl), np.round(c, 1)))
print("triangles des faces vues", tot)
