# -*- coding: utf-8 -*-
"""angles entre normales voisines des grilles du karman, selon le nombre de colonnes"""
import sys, os
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry", "formes"): sys.modules[m] = MagicMock()
SF = sys.argv[1]; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "neuf"), SF, os.path.dirname(SF)]; import numpy as np
import pieces_fus_karman as K
an = lambda a, b: np.degrees(np.arccos(np.clip((a * b).sum(-1), -1, 1)))
T1 = K._table()["T_BAS"]; q = lambda x: "p50 %.1f p95 %.1f max %.1f" % (np.median(x), np.percentile(x, 95), x.max())
for n, m, ang in ((14, 30, 2.2), (16, 32, 2.2), (18, 34, 2.2), (18, 34, 3.5), (20, 34, 3.5), (18, 34, 5)):
    th = np.r_[np.linspace(K.A_JOINT1 + K.CREUX, -134, 18), np.linspace(-134, T1 + 128, m)[1:]]; s = K.noeuds(th, n, angle=ang); t = np.repeat(th[:, None], n + 1, 1); P, N = K.nappe(t, s), K.normale(t, s)
    a1, a2 = an(N[1:], N[:-1]), an(N[:, 1:], N[:, :-1]); l1, l2 = np.linalg.norm(P[1:] - P[:-1], axis=2) * 25.4, np.linalg.norm(P[:, 1:] - P[:, :-1], axis=2) * 25.4
    print("n %d rangs nez %d angle %.1f : le long %s | en travers %s | mm le long %s | mm en travers %s | triangles %d" % (n, m, ang, q(a1), q(a2), q(l1), q(l2), 2 * (len(th) - 1) * n))
    if n == 18 and ang == 3.5: print("  nez, le long :", q(a1[18:]), " en travers :", q(a2[18:]), " haut en travers", q(a2[:18]), "en travers par colonne", a2[18:].max(0).round(0), a2[:18].max(0).round(0))
