import sys, os, numpy as np, math
SF = sys.argv[1]; sys.path[:0] = [SF, os.path.dirname(SF)]
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry"): sys.modules[m] = MagicMock()
import pieces_fus_karman as K, surface_fuselage as S, surface_lisse as SL
print([n for n in dir(K) if n.isupper()][:80]); t0, t1 = -300.0, -100.0
t = np.linspace(K.T0 if hasattr(K, "T0") else -232, -120, 5); print(K.nappe.__doc__); print(getattr(K, "T_BAS", None))
