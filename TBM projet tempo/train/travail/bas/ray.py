# ray.py : pour des points d'image (repere 1172 px) et des w donnes, (x, s) dans le repere d'un compas
import sys, numpy as np
sys.argv, A = [sys.argv[0]], sys.argv[1:]
B = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"; sys.path.insert(0, B)
import t31 as T
v, g = A[0], A[1]; V = T.Vue(v); W = [float(q) for q in A[2].split(",")]
for q in A[3:]:
    u = np.array([float(k) for k in q.split(",")]); r = []
    for w in W:
        p = np.array([0.0, 4.8])
        for _ in range(8):
            Q = np.array([[p[0], p[1], w], [p[0] + .01, p[1], w], [p[0], p[1] + .01, w]]); uv = V.proj(g, Q, T.LOC[g]); J = np.stack([(uv[1] - uv[0]) / .01, (uv[2] - uv[0]) / .01], 1); p = p + np.linalg.solve(J, u - uv[0])
        r.append("w%.2f:(%.3f, %.3f u%.3f)" % (w, p[0], p[1], T.K.dist(T.K.COMPAS_GENOU_T, T.K.COMPAS_BAS_T) - p[1] if hasattr(T, "K") and hasattr(T.K, "dist") else p[0] * 0 + 5.40 - p[1]))
    print(q, " ".join(r))
