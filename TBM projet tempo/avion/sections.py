# compare la section du capot des deux copies (ancienne : dossier du fuselage ; reunie : avion/src)
import sys, json, subprocess
from unittest.mock import MagicMock
sys.dont_write_bytecode = True
if len(sys.argv) == 3:
    R = [json.loads(subprocess.run([sys.executable, "-X", "utf8", "-B", __file__, d, "x", ""], capture_output=True, text=True).stdout.strip().splitlines()[-1]) for d in sys.argv[1:3]]
    import numpy as np
    for s in R[0]:
        A, B = np.array(R[0][s]), np.array(R[1][s]); print("s", s, "max %.3f" % np.abs(A - B).max()); print("   ", " ".join("%+.2f" % v for v in (A - B)))
    sys.exit()
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree", "mathutils.kdtree"): sys.modules[m] = MagicMock()
sys.path[:0] = [sys.argv[1], "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"]; import numpy as np, pieces_capot as C
try: from bombe_ventre import delta
except Exception: delta = lambda x, s: 0 * x
o = {}
for s in (61.5, 64.5, 67.5, 69.3, 69.4, 70.5, 72.0, 73.3):
    P = np.array(C.section(s, 1600)); P = P[P[:, 0] >= -1e-6]; P[:, 1] += np.where(P[:, 1] < -6, delta(P[:, 0], s), 0); t = np.degrees(np.arctan2(P[:, 0], P[:, 1] - 3.0)); r = np.hypot(P[:, 0], P[:, 1] - 3.0); k = np.argsort(t); o[str(s)] = np.interp(np.arange(0, 181, 7.5), t[k], r[k]).tolist()
print(json.dumps(o))
