# ecart entre la peau du capot (PC) et la surface du fuselage (S) autour du joint
import sys
from unittest.mock import MagicMock
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"
sys.dont_write_bytecode = True
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
sys.path[:0] = [W + "/compartiment/src", W + "/fuselage/src"]
import numpy as np, math
import pieces_capot as PC, surface_fuselage as S
for s in (68.5, 69.0, 69.3, 69.5, 69.8, 70.1, 70.4):
    a = -3.85 - s; L = PC._coupe(s)[1][-1]
    q = np.array([PC.pt(s, l, 1, 0) for l in np.linspace(0, L, 90)]); y = q[:, 1]; x = q[:, 0]
    th = np.arctan2(x, y - 3.0); P = S.point(np.clip(th, 0, math.pi), np.full(len(th), a), 0.0)
    rc = np.hypot(x, y - 3.0); rs = np.hypot(P[:, 0], P[:, 1] - 3.0); d = rc - rs; f = lambda v: d[np.argmin(abs(y - v))]
    print("s %.1f a %.2f : capot - fuselage max %+.3f min %+.3f ; en haut %+.3f, y12 %+.3f, y5 %+.3f, y0 %+.3f, y-8 %+.3f, bas %+.3f" % (s, a, d.max(), d.min(), d[0], f(12), f(5), f(0), f(-8), d[-1]))
