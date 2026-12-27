import sys
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/compartiment/src"); sys.dont_write_bytecode = True
import numpy as np, pieces_alentour as PA
S = lambda P: np.array([P[0], P[1], -3.85 - P[2]]); Q = PA._q2(); print(PA.__file__)
print("C1, D1", np.round(S(PA.C1), 2), np.round(PA.D1, 3), "C1+4.6 D1", np.round(S(PA.C1 + PA.D1 * 4.6), 2), "C1+3.6", np.round(S(PA.C1 + PA.D1 * 3.6), 2))
print("_bas", {s: np.round(S(PA._bas(s)), 2).tolist() for s in (47.1, 44.0, 40.9, 40.4, 38.6)}, "b tige", np.round(S(PA._l(Q, -.10, -3.32, -.45)), 2), "L(0,0,-9), -8.3", np.round(S(PA._l(Q, 0, 0, -9)), 2), np.round(S(PA._l(Q, 0, 0, -8.3)), 2))
