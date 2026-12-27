# -*- coding: utf-8 -*-
"""Distance libre (mm) entre les pedales (pendule et frein dans toutes leurs positions) et le reste du poste, et entre pedales et caisson. Sans Blender."""
import sys; sys.argv = [sys.argv[0], "1.8"]
src = open("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/src/jeux_libres.py", encoding="utf8").read(); exec(src[:src.index("\nR_ = {}\n")])
R_ = {}; cais = {n: seme(tri(n), pas, g) for n in ("PAL_001_FIXE", "PAL_006_FIXE")}
for a, b, ref, x in (("PAL_001", "PAL_002", 1, PX + PDX), ("PAL_003", "PAL_004", 1, PX - PDX), ("PAL_006", "PAL_007", -1, -PX + PDX), ("PAL_008", "PAL_009", -1, -PX - PDX)):
    x0 = PX + PDX; s = 1 if abs(x - x0) < 1e-6 else None; base = {n: seme(tri(n), pas, g) for n in ("PAL_001", "PAL_002")}
    def place(P):                                          # pedale PAL_001 deplacee, ou retournee pour sa jumelle (le caisson central est entre les deux)
        q = P - [x0 * 25.4, 0, 0]; q = q * [1 if (x > 0) == (abs(x) > PX) else -1, 1, 1]; return q + [x * 25.4, 0, 0]
    A0, B0 = place(base["PAL_001"]), place(base["PAL_002"]); p = np.array([x, *PIVOT]) * 25.4; q0 = np.array([x, PY, PA]) * 25.4; T_ = np.vstack([A0, B0]); lo, hi = T_.min(0) - 130, T_.max(0) + 130; A, I, noms, P = arbres(lo, hi); fx = cKDTree(cais["PAL_001_FIXE" if x > 0 else "PAL_006_FIXE"])
    for d in (-16, -8, 0, 8, 16):
        Q = rot(np.array([-1., 0, 0]), d)
        for f in (0, 5, 10, 15):
            Z = rot(np.array([1., 0, 0]), f); va = (A0 - p) @ Q.T + p; vb = ((B0 - q0) @ Z.T + q0 - p) @ Q.T + p
            for n, v in ((a, va), (b, vb)):
                q, i = A.query(v, distance_upper_bound=60.0, workers=1); w = np.isfinite(q)
                for m in np.unique(I[i[w]]): e = I[i[w]] == m; j_ = np.argmin(q[w][e]); R_.setdefault((n, noms[m]), []).append((round(float(q[w][e][j_]), 1), d, f, (v[w][e][j_] / 25.4).round(2).tolist()))
                q, i = fx.query(v, workers=1); j_ = int(np.argmin(q)); R_.setdefault((n, "caisson"), []).append((round(float(q[j_]), 1), d, f, (v[j_] / 25.4).round(2).tolist()))
for (k, n), L in sorted(R_.items(), key=lambda z: min(z[1])[0]): b = min(L); print("%s / %-22s plus petit jeu %5.1f mm : palonnier %+d, frein %d, en %s" % (k, n, b[0], b[1], b[2], b[3]))
