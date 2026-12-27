# -*- coding: utf-8 -*-
"""bord interieur (sur le ventre) des carenages dessous et arriere, tel que maille : sommets, angle a chaque sommet, fleche contre la courbe lisse.   python bord_dedans.py <src fuselage>"""
import sys, os
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry", "formes"): sys.modules[m] = MagicMock()
SF = sys.argv[1]; sys.path[:0] = ([os.path.join(os.path.dirname(os.path.abspath(__file__)), "neuf")] if "neuf" in sys.argv else []) + [SF, os.path.dirname(SF)]; import numpy as np
import pieces_fus_karman as K
CAP = {}; K.coque = lambda nom, L, *a, **k: CAP.__setitem__(nom, L)
K.pan_plan = lambda *a, **k: dict(P=np.zeros((0, 3)), N=np.zeros((0, 3)), F=[], UV=np.zeros((0, 2)), fin=[], TS=None); K.contour_oxy = lambda *a, **k: None
for f in (sys.argv[2].split(",") if len(sys.argv) > 2 else ["dessous", "arriere_g"]): fn = getattr(K, "carenage_" + f); fn(1) if f in ("avant", "dessous") else fn()
for nom, L in CAP.items():
    for i, b in enumerate(L):
        if not len(b["F"]): continue
        P = b["P"]; E = {}
        for f in b["F"]:
            f = list(f)
            for u, v in zip(f, f[1:] + f[:1]): E[(u, v)] = E.get((u, v), 0) + 1
        B = [(u, v) for (u, v) in E if (v, u) not in E]; S_ = {}
        for u, v in B: S_[u] = v
        vu = set(); print(nom, i, "bord", len(B))
        while S_:
            u0 = next(iter(S_)); c = [u0]; u = S_.pop(u0)
            while u != u0 and u in S_: c.append(u); u = S_.pop(u)
            Q = P[c]; d = np.roll(Q, -1, 0) - Q; l = np.linalg.norm(d, axis=1); d /= np.maximum(l[:, None], 1e-9); an = np.degrees(np.arccos(np.clip((d * np.roll(d, 1, 0)).sum(1), -1, 1)))
            for q, x, y in zip(Q, l, an): print("   x %7.2f y %7.2f a %8.2f   vers le suivant %5.2f po   angle %5.1f" % (*q, x, y))
