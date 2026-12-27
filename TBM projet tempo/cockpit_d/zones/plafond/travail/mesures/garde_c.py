import runpy, numpy as np, io, contextlib
b = io.StringIO()
with contextlib.redirect_stdout(b): Q = runpy.run_path("../travail/mesures/coque_c.py", run_name="__main__")
import disj as DJ, repere as R
S, M, croise, bouge, W, T = [Q[k] for k in ("S", "M", "croise", "bouge", "W", "T")]
V, K = S["DIS_002"]; m = M["DIS_002"]; print(m)
for x in range(60, 100, 5):
    U = bouge(V, m, x); c = croise(U, K, W, T); uv = np.array([DJ.BN.uv(p / 25.4) for p in U]); print(x, "croisements", len(c), " u min %.1f ; a max %.3f" % (uv[:, 0].min(), (U[:, 2] / 25.4).max()), " levier NORM/EMER :", len(croise(U, K, *S["DIS_001"])))
for d in (0, 1, 2, 3): pass
V, K = S["DRO_010"]; c = croise(V, K, W, T); P = V[K[c[:, 0]]].mean(1) / 25.4; print("DRO_010", P.round(2)[:6].tolist(), "boite", (V.min(0) / 25.4).round(3), (V.max(0) / 25.4).round(3))
