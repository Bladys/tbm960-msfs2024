import sys; sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[1] + "/..")
import numpy as np, math
import cotes_fuselage as F
C = np.asarray(F.contour("soute")[1], float); d = np.roll(C, -1, 0) - C; l = np.linalg.norm(d, axis=1); t = np.degrees(np.unwrap(np.arctan2(d[:, 1], d[:, 0]))); v = np.abs(np.diff(np.r_[t, t[0] + np.sign(t[-1] - t[0]) * 360]))
print(len(C), "points", "l", l.min(), l.max(), "virage max", v.max(), "perimetre", l.sum()); print(np.round(np.c_[C, l, v][v > 1][:40], 3).tolist())
