# -*- coding: utf-8 -*-
import sys, json, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/helice5")
from optimise_cfd import *
noms = ["cd0", "e", "ks", "pw", "thr"]
def ecarts(x, fixe, beta_go=None):
    k = dict(zip(noms, x)); k.update(fixe); L = []
    for V, q, c, w in CIB:
        t, b, d = equilibre(V, q * 24.42, **k)
        if np.isnan(t): L.append(5.); continue
        L.append(w * (t / c - 1) * 100 / (2 if q >= 99 else 4))
    return np.array(L)
bas, haut = [.006, .15, .8, 1.3, .92], [.035, 1.6, 6., 8., 1.2]
for AR, pente in ((4.5, 3.1), (4.5, 3.6), (5.0, 3.6)):
    best = None
    for x0 in ([.012, .5, 2.0, 2., 1.02], [.014, .9, 1.4, 1.7, 1.02]):
        s = least_squares(ecarts, x0, bounds=(bas, haut), args=(dict(AR=AR, pente=pente, rat=.659),), diff_step=.02, max_nfev=25, x_scale=[.01, .4, 1.5, 2, .1])
        if best is None or s.cost < best.cost: best = s
    k = dict(zip(noms, best.x)); k.update(AR=AR, pente=pente, rat=.659); print("AR %.1f pente %.1f : cout %.1f " % (AR, pente, best.cost), " ".join("%s %.4f" % z for z in k.items()))
    print("    ", " ".join("%d/%d:%.0f(%+.1f%%)" % (V, q, t, 100 * t / c - 100) for V, q, c, w in CIB for t in [equilibre(V, q * 24.42, **k)[0]]))
    for bg in (.1, 1.5, 3., 4.5): t, q, d = equilibre(0, None, 1157., beta=bg, **k); print("     ralenti sol calage %.1f : poussee %.0f lb, couple %.1f %%" % (bg, t, q / 24.42), end=" ;")
    print(); sys.stdout.flush()
