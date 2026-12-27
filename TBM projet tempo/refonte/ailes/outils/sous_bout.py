# -*- coding: utf-8 -*-
"""ecart entre la surface commune (cotes_aile.y_bas) et le dessous du bout d'aile lisse (module saumon), sans Blender."""
import sys, numpy as np
from unittest.mock import MagicMock
sys.dont_write_bytecode = True
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry", "mathutils.kdtree"): sys.modules[m] = MagicMock()
sys.path.insert(0, "refonte/atelier/commun"); import chemin
import cotes_aile as G, types
P = types.ModuleType('P'); t = open('refonte/atelier/aile/pieces_aile_saumon.py', encoding='utf-8').read(); exec(compile(t[:t.index('# ================================================================== 6. VIS')], 'saumon', 'exec'), P.__dict__)
v = np.linspace(.5, 38, 1500)
for f, w in (("b", v), ("h", -v)):
    print("face", f)
    for a in (-150., -156., -160., -164., -168., -172.):
        L = []
        for x in (240.4, 241, 241.5, 242, 242.5, 243, 244):
            q = np.full(len(w), x)
            for _ in range(6): X = P.pt(q, w); q = q + (x - X[:, 0])
            i = np.argsort(X[:, 2]); y = float(np.interp(a, X[i, 2], X[i, 1])); g = float(np.ravel((G.y_bas if f == "b" else G.y_haut)(x, np.array([a])))[0]); L.append("%.0f:%+.3f" % (x * 10, y - g))
        print(a, " ".join(L))
