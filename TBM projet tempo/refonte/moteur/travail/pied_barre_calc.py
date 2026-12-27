# -*- coding: utf-8 -*-
"""Ou finit la barre aujourd'hui, ou elle doit finir (06), et ce que cela change dans _tirant."""
import sys, io, contextlib; from unittest.mock import MagicMock; sys.dont_write_bytecode = True; TR = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/"
for m in ("bpy", "bmesh", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
sys.path.insert(0, TR); import mathutils_np; sys.modules["mathutils"] = sys.modules["mathutils.geometry"] = mathutils_np; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/avion/src")
import numpy as np
with contextlib.redirect_stdout(io.StringIO()): import pieces_capot as P
S = lambda p: (round(float(p[0]), 2), round(float(p[1]), 2), "s %.2f" % (-3.85 - float(p[2])))
for c in (1, -1):
    T = P._tirant(c); F, u, L = T["F"], T["u"], T["L"]; o = F - u * L; b0 = F - u * .78; b1 = np.array([c * 20.60, 10.93, -3.85 - 65.11]); u1 = (b1 - o) / np.linalg.norm(b1 - o); F1 = b1 + u1 * .78
    print("cote", c, "pivot", S(o), "F", S(F), "L %.2f" % L, "bout de la barre", S(b0), "-> vrai", S(b1), "ecart %.2f in" % np.linalg.norm(b1 - b0), "| nouveau F", S(F1), "nouvelle L %.2f" % np.linalg.norm(F1 - o), "angle entre les deux axes %.2f deg" % np.degrees(np.arccos(u @ u1)), "| decalage de F par rapport a la bouche", (F1 - T["bouche"]).round(2), "au lieu de", (F - T["bouche"]).round(2))
