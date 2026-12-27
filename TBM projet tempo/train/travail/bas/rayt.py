# rayt.py : rayons de la vue a08_f dans le repere T (groupe COULISSANT) ; Y en fonction de Z pour des points d'image
import sys, numpy as np
sys.argv, A = [sys.argv[0]], sys.argv[1:]
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"); import t31 as T
V = T.Vue(A[0]); g = "COULISSANT"
def ray(u, v):
    a, b = V.rayon(g, u, v, -1.0), V.rayon(g, u, v, 1.0); return a, b - a
E = np.linalg.inv(V.M[g] @ T.K.T2H); C = E[:3, :3] @ (-V.R.T @ V.t) + E[:3, 3]; print("camera T", np.round(C, 2))
Z = [float(q) for q in A[1].split(",")]
for q in A[2:]:
    u, v = (float(k) for k in q.split(",")); p = V.plein(u, v); d = E[:3, :3] @ (V.R.T @ np.array([(p[0] - V.c[0]) / V.f, (p[1] - V.c[1]) / V.f, 1.0])); print("%-10s" % q, "dY/dZ %.3f dX/dZ %.3f " % (d[1] / d[2], d[0] / d[2]), " ".join("Z%.2f:(%.3f, %.3f)" % (z, *(C + (z - C[2]) / d[2] * d)[:2]) for z in Z), " rayon mini %.3f" % (abs(C[0] * d[2] - C[2] * d[0]) / np.hypot(d[0], d[2])))
