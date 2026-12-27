# marche entre le capot reuni et la peau du fuselage au joint, et entre la peau du ventre et les trappes ; python raccord.py <src nez> <src fuselage>
import sys, os, subprocess, json
from unittest.mock import MagicMock
sys.dont_write_bytecode = True
if len(sys.argv) == 3:
    A = json.loads(subprocess.run([sys.executable, "-X", "utf8", "-B", __file__, sys.argv[1], "nez", ""], capture_output=True, text=True).stdout.strip().splitlines()[-1]); B = json.loads(subprocess.run([sys.executable, "-X", "utf8", "-B", __file__, sys.argv[2], "fus", json.dumps(A["P"])], capture_output=True, text=True).stdout.strip().splitlines()[-1])
    import numpy as np
    P, d = np.array(A["P"]), np.array(B["d"])
    for (x, y, a), e in zip(P, d): print("RACCORD x %6.2f y %6.2f a %6.2f  fuselage - capot %+.3f" % (x, y, a, e))
    print("RACCORD ecart max %.3f moyen %.3f" % (np.abs(d).max(), np.abs(d).mean())); sys.exit()
for m in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree", "mathutils.kdtree"): sys.modules[m] = MagicMock()
sys.path.insert(0, sys.argv[1]); import numpy as np
if sys.argv[2] == "nez":
    import pieces_capot as C
    L = C._coupe(69.4)[1][-1]; print(json.dumps(dict(P=[[float(v) for v in C.pt(69.4, l, c)] for c in (1, -1) for l in np.linspace(.3, L * .995, 22)])))
else:
    import surface_fuselage as S
    P = np.array(json.loads(sys.argv[3])); r = np.hypot(P[:, 0], P[:, 1] - S.Y0); th = np.degrees(np.arctan2(P[:, 1] - S.Y0, P[:, 0])) if False else None
    from inspect import signature
    d = []
    for p in P:
        # rayon du fuselage dans la direction de p, autour de (0, Y0)
        t = np.linspace(-np.pi, np.pi, 1441); 
        break
    T = np.linspace(-np.pi, np.pi, 2881); Q = np.array(S.point(T, np.full(len(T), P[0, 2]))); a0 = np.arctan2(Q[:, 1] - S.Y0, Q[:, 0]); R0 = np.hypot(Q[:, 0], Q[:, 1] - S.Y0); k = np.argsort(a0)
    d = (np.interp(np.arctan2(P[:, 1] - S.Y0, P[:, 0]), a0[k], R0[k], period=2 * np.pi) - r).tolist(); print(json.dumps(dict(d=[float(v) for v in d])))
