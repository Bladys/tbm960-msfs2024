import sys
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1])
import numpy as np, pieces_fus_coffre as C
Q = np.array(C.GPU_TROU, float); print(sys.argv[1][-22:], Q.shape, "x %.2f a %.2f, y %.2f a %.2f, a %.2f a %.2f" % (*(f(Q[:, i]) for i in range(3) for f in (np.min, np.max)),), "somme", round(float(np.abs(Q).sum()),3))
