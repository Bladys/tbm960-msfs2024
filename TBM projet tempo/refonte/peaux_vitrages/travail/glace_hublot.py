import sys, os
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry", "formes"): sys.modules[m] = MagicMock()
SF = sys.argv[1]; sys.path[:0] = [SF, os.path.dirname(SF)]
import numpy as np, inspect
import pieces_fus_vitrage as V
F, T = V.F, V.T; src = inspect.getsource(V); print([n for n in dir(F) if not n.startswith("_")])
for n in sys.argv[2].split(","):
    k, c = F.contour(n); kl = V.BL.lisse(k); C = V.leger(k, T.decale(c, -.10), .010, 3.5); c0 = c.mean(0)
    for ax in (0, 1):
        x = np.tile(c0, (15, 1)); x[:, ax] = np.linspace(c[:, ax].min() + .3, c[:, ax].max() - .3, 15)
        for nm, q in (("S", k), ("SL", kl)): N = q.normale(x); a = np.degrees(np.arctan2(N[:, 1], abs(N[:, 0]))); print(n, "axe", ax, nm, np.round(np.diff(a, 2), 2))
    print("ecart S SL au hublot (mm)", np.round(np.abs((k.point(C) - kl.point(C))).max() * 25.4, 2))
