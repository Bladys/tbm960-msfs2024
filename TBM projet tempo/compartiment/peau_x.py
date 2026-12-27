import sys
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/compartiment/src"]
import numpy as np, pieces_capot as PC
print("x de la peau interieure (EP .14) selon y et s")
Y = [15, 14, 13, 12, 11, 10, 9, 8, 6, 4, 2, 0, -2, -4, -6, -8, -10]
print("  s  " + " ".join("%6d" % y for y in Y))
for s in (32, 36, 40, 45, 50, 55, 60, 65, 67, 69.3, 71):
    L = []
    for y in Y:
        try: L.append("%6.2f" % PC.pt(s, PC.abscisse(s, y=y), 1, PC.EP)[0])
        except Exception as e: L.append("   -  ")
    print("%5.1f" % s, " ".join(L))
