# -*- coding: utf-8 -*-
"""angle maximal et taille par colonne et par rangee des grilles d'un carenage.   python angles_col.py <SF> dessous [numero du morceau]"""
import sys, os
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry", "formes"): sys.modules[m] = MagicMock()
SF = sys.argv[1]; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "neuf"), SF, os.path.dirname(SF)]; import numpy as np
import pieces_fus_karman as K
CAP = {}; K.coque = lambda nom, L, *a, **k: CAP.__setitem__(nom, L); K.pan_plan = lambda *a, **k: dict(P=np.zeros((0, 3)), N=np.zeros((0, 3)), F=[], UV=np.zeros((0, 2)), fin=[], TS=None); K.contour_oxy = lambda *a, **k: None
G = []; p0 = K.pan
def pan(*a, **k): b = p0(*a, **k); b["forme"] = (np.asarray(k["P"]).shape[:2] if k.get("P") is not None else np.broadcast_arrays(np.asarray(a[0], float), np.asarray(a[1], float))[0].shape); return b
K.pan = pan; f = sys.argv[2]; fn = getattr(K, "carenage_" + f); fn(1) if f in ("avant", "dessous") else fn(); np.set_printoptions(linewidth=250, precision=1, suppress=True)
for nom, L in CAP.items():
    for i, b in enumerate(L):
        if "forme" not in b or (len(sys.argv) > 3 and i != int(sys.argv[3])): continue
        ni, nj = b["forme"]; P, N = b["P"].reshape(ni, nj, 3), b["N"].reshape(ni, nj, 3); an = lambda a, b: np.degrees(np.arccos(np.clip((a * b).sum(-1), -1, 1))); tr = an(N[:, 1:], N[:, :-1]); lo = an(N[1:], N[:-1]); dt, dl = np.linalg.norm(np.diff(P, axis=1), axis=2) * 25.4, np.linalg.norm(np.diff(P, axis=0), axis=2) * 25.4
        print(nom, i, ni, "rangees x", nj, "colonnes"); print(" colonnes : angle max", tr.max(0)); print("            angle median", np.median(tr, 0)); print("            mm median", np.median(dt, 0)); print(" rangees : bras", P[:, nj // 2, 2]); print("           angle max", lo.max(1)); print("           angle median", np.median(lo, 1)); print("           mm median", np.median(dl, 1)); print("           en travers max", tr.max(1))
