import sys, os, numpy as np
from unittest.mock import MagicMock
W, SF = sys.argv[1], sys.argv[2]; sys.path[:0] = [W + "/neuf", SF, os.path.dirname(SF)]
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry"): sys.modules[m] = MagicMock()
import pieces_fus_peau as PP, tolerie as T, surface_lisse as SL
for tr, c in (("AV", "G"), ("AV", "D"), ("AV", "V"), ("MI", "G"), ("MI", "D"), ("AR", "G"), ("AR", "D"), ("AR", "V")):
    k = T.Carte(PP.T0[c])
    for n, C in PP.trous_panneau(tr, c):
        u = T.direct(k.de_theta(C)); d = np.linalg.norm(np.roll(u, -1, 0) - u, axis=1); e = (np.roll(u, -1, 0) - u) / d[:, None]; w = np.degrees(np.arctan2(e[:, 0] * np.roll(e, 1, 0)[:, 1] - e[:, 1] * np.roll(e, 1, 0)[:, 0], (e * np.roll(e, 1, 0)).sum(1))); i = np.argsort(d)[:4]
        print("%s_%s %-14s %3d points, cotes %.3f a %.3f, tour %.1f, pointes %s" % (tr, c, n, len(u), d.min(), d.max(), d.sum(), [(round(float(u[j, 0]), 2), round(float(u[j, 1]), 2), round(float(d[j]), 4), round(float(w[j]), 1)) for j in i]))
