import sys, os
from unittest.mock import MagicMock
for m in ("bpy", "bmesh", "mathutils", "mathutils.bvhtree", "mathutils.geometry"): sys.modules[m] = MagicMock()
SF = sys.argv[1]; sys.path[:0] = [SF, os.path.dirname(SF)]
import numpy as np, pieces_fus_peau as P, cotes_fuselage as F
n = {}
for l in P.traces():
    X = np.array(l["P"]); 
    for t, (a0, a1) in F.STATIONS.items():
        Q = P._limite(X, a0 + (.3 if t == "AV" else 0), a1 - (.3 if t == "AR" else 0)); M = P._morceaux(Q, ~P.cache(Q)) if len(Q) > 2 else []
        for R in M: n.setdefault((l["genre"], t), []).append((round(float(R[:, 2].max()), 2), round(float(R[:, 2].min()), 2), len(R)))
for k, v in n.items(): print(k, len(v), v if k[0] == "joint" else "")
