# -*- coding: utf-8 -*-
import numpy as np, sys
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/helice5")
import optimise2 as o
from scipy.optimize import least_squares, brentq
o.COEF[:] = list(np.load("H:/TBM 980/TBM 960/TBM projet tempo/helice5/coef.npy")); kt = 1.68781; C = 24.42; BASE = dict(pales=4, AR=3.6)
def pousse(V, Q, np_=1925, rho=o.RHO0, bmin=-3, **k):
    f = lambda b: o.forces(V, np_, b, rho, **k)[1] - Q; bs = np.linspace(bmin, 62, 131); y = o.forces(V, np_, bs, rho, **k)[1] - Q; i = np.where((y[:-1] < 0) & (y[1:] >= 0))[0]
    b = brentq(f, bs[i[0]], bs[i[0] + 1]) if len(i) else bmin; T, q, al = o.forces(V, np_, b, rho, **k); return float(T), b, float(al)
B = [(0, 15, 760, 1), (0, 37, 1590, 1), (0, 69, 2330, 1), (0, 100, 2830, 1.3), (40, 100, 2600, 1), (60, 100, 2420, 1), (80, 100, 2230, 1.5)]
for v, c in ((100, 100), (113, 100), (125, 100), (142, 100), (182, 100), (209, 100), (234, 100), (104, 45), (104, 54), (135, 28), (135, 57), (183, 43), (183, 35), (260, 100)): B.append((v, c, pousse(v * kt, c * C, **BASE)[0], 4.0 if c == 100 else 2.5))
def essai(noms, x0, bas, haut, fixe=None, dit=True):
    fixe = fixe or {}; mk = lambda x: dict(zip(noms, x), **fixe); res = lambda x: [(pousse(v * kt, c * C, **mk(x))[0] - t) / 40 * w for v, c, t, w in B]
    s = least_squares(res, x0, bounds=(bas, haut), diff_step=.01, max_nfev=50); k = {a: float(b) for a, b in mk(s.x).items()}
    if dit: print("cout %6.1f " % s.cost, " ".join("%s %.3f" % z for z in k.items()))
    return s.cost, k
if __name__ == "__main__":
    noms = ["AR", "cd0", "e", "ks", "pw", "thr"]; best = None
    for rat in (.659, .70, .75, .80):
        for x0 in ([4.5, .012, .5, 2.0, 2, 1.02], [4.5, .015, .4, 3.0, 4, 1.05]):
            c, k = essai(noms, x0, [3.8, .006, .15, 1.0, 1.5, .95], [6.5, .035, 1.2, 6, 10, 1.12], dict(rat=rat))
            if best is None or c < best[0]: best = (c, k)
    k = best[1]; print("CHOIX", k)
    for v, c, t, w in B: a, b = pousse(v * kt, c * C, **k), pousse(v * kt, c * C, **BASE); print("V %3d kt couple %3d %% : visee %5.0f  nouvelle %5.0f (%+.1f %%, pas %4.1f, incidence %4.1f)   actuelle %5.0f (pas %4.1f)" % (v, c, t, a[0], 100 * (a[0] / t - 1), a[1], a[2], b[0], b[1]))
