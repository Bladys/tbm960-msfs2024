import sys, math, types, numpy as np
from unittest.mock import MagicMock
for _m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry"): sys.modules[_m] = MagicMock()
sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src")
import pieces_capot as P
for s in (20., 28.5, 34., 45., 60., 72.):
    d = P.demi(s); h = len(P.haut(s)); v = np.diff(d, axis=0); L = np.linalg.norm(v, axis=1); a = np.degrees(np.unwrap(np.arctan2(v[:, 1], v[:, 0]))); t = np.diff(a)
    k = [i for i in range(1, len(d) - 1) if -22 < d[i, 1] < -9]
    print("s", s, "raccord a l'indice", h - 1, "y", round(d[h - 1, 1], 2))
    print("  " + " ".join("%.2f/%.2f:%.1f(%.2f)" % (d[i, 0], d[i, 1], t[i - 1], L[i]) for i in k))
