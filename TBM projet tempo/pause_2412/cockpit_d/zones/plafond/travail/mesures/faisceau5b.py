# -*- coding: utf-8 -*-
import numpy as np, itertools, time
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
import faisceau as F, faisceau5 as G
from calage_plafond import tole
p3 = np.load("faisceau.npy"); c3, Y0, K, X3 = F.depaq(p3); rng = np.random.default_rng(1)
def pnp(vue, X, q, f0, pos0, essais=60):
    best = None; X = np.array(X); q = np.array(q, float)
    def r_(v): return np.r_[((F.proj(vue, v, X) - q) / 2).ravel(), (v[0] - f0) / 150, (v[7] - .3) / .3, (v[4:7] - pos0) / 6]
    for i in range(essais):
        R = rng.normal(0, .7, 3); v0 = np.r_[f0, R, pos0 + rng.normal(0, 2, 3), .3]
        try: r = least_squares(r_, v0, x_scale=[100, .1, .1, .1, 3, 3, 3, .1], loss="soft_l1", max_nfev=120)
        except Exception: continue
        if best is None or r.cost < best.cost: best = r
    print(vue, "pnp cout %.1f" % best.cost, "f %.0f pos %s k %.2f" % (best.x[0], best.x[4:7].round(1), best.x[7]), (F.proj(vue, best.x, X) - q).round(1).tolist(), flush=True); return best.x
n = ["pa_rd", "pa_rg", "airD", "mol", "projDr", "pa_vg", "pa_vd"]; a = pnp("12a", [X3[i] for i in n], [G.OBS["12a"][i] for i in n], 700, np.array([4, 22, -140.]))
n = ["airD", "ox_rd"]; b = pnp("12b", [tole(*k) for k in G.PAN] + [X3[i] for i in n], list(G.PAN.values()) + [G.OBS["12b"][i] for i in n], 700, np.array([6, 22, -137.]))
Q = list(p3[26:].reshape(-1, 2)) + [np.array([1.5, -137.]), np.array([0, -150.]), np.array([0, -152.])]
p0 = np.concatenate([p3[:24], b, a, [Y0, K, -136.5], np.ravel(Q)]); xs = np.concatenate([[100, .1, .1, .1, 3, 3, 10, .1]] * 5 + [[.2, .002, 1], np.ones(2 * len(G.noms))]); t = time.time()
r = least_squares(G.res, p0, x_scale=xs, loss="soft_l1", max_nfev=120); print("joint", round(r.cost, 1), round(time.time() - t), "s")
c, Y0, K, As, X = G.depaq(r.x); R, D = G.res(r.x, True); print("Y0 %.2f K %.4f As %.1f" % (Y0, K, As))
for v in G.VUES: print(v, "f %.0f pos %s k %.2f" % (c[v][0], c[v][4:7].round(1), c[v][7]), D[v])
for n in F.noms: print("%-7s x %6.2f  y %6.2f  a %8.2f" % (n, *X[n]))
np.save("faisceau5.npy", r.x)
