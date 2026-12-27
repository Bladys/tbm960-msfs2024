import sys, os; sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; sys.path.insert(0, A[0] + "/.."); sys.path.insert(0, A[0])
import numpy as np, math
import pieces_fus_coffre as C
def tour(D):
    d = np.roll(D, -1, 0) - D; t = np.degrees(np.unwrap(np.arctan2(d[:, 1], d[:, 0]))); v = np.abs(np.diff(np.r_[t, t[0] + 360 * np.sign(t[-1] - t[0])])); return v
import cotes_fuselage as F
c = np.asarray(F.contour("soute")[1], float); v = tour(c); print("contour", len(c), "points, virages > 1 :", np.round(v[v > 1], 1).tolist()[:60])
for p in (5.4, 6.2, 7.0, 8.0):
    for f, l in ((C.echantillon, 2.2), (C.contour_gaches, 2.2)):
        try: q = np.asarray(f(C.CS, p, l) if f is C.echantillon else f(p, l)); v = tour(q); print(p, f.__name__, len(q), "points ; virages max", np.round(np.sort(v)[-8:], 1).tolist())
        except Exception as e: print(p, f.__name__, "erreur", e)
