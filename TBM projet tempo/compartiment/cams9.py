import json, os, contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    import mesure as M
import numpy as np
from scipy.spatial.transform import Rotation as Rot
V = M.V; O = {}
for im, q in M.Q.items():
    k = V.EV[im] / V.E2; O[im] = dict(R=Rot.from_rotvec(q[:3]).as_matrix().tolist(), C=q[3:6].tolist(), f=float(np.exp(q[6]) * k), cx=float(V.CX[im] + q[8]), cy=float(V.CY[im] + q[9]), taille=[V.LARG[im] * V.EV[im], 2160 * V.EV[im]], k1=float(q[7]))
json.dump(O, open("cams9.json", "w"), indent=1); print({k: (round(v["f"]), [round(x) for x in v["taille"]], round(v["k1"], 3)) for k, v in O.items()})
