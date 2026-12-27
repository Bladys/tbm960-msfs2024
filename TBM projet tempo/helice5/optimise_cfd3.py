# -*- coding: utf-8 -*-
import sys, json, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/helice5")
from optimise_cfd import *
noms = ["cd0", "e", "ks", "thr"]
def ecarts(x, fixe):
    k = dict(zip(noms, x)); k.update(fixe); L = []
    for V, q, c, w in CIB:
        t, b, d = equilibre(V, q * 24.42, **k); L.append(5. if np.isnan(t) else w * (t / c - 1) * 100 / (2 if q >= 99 else 4))
    return np.array(L)
for pw, kmin, dlt in ((2., .3, 1.5), (2., .3, 0.5), (3., .5, 1.5)):
    s = least_squares(ecarts, [.01, .65, .8, .98], bounds=([.005, .2, kmin, .9], [.03, 1.6, 3., 1.15]), args=(dict(AR=4.5, pente=3.1, rat=.659, pw=pw, delta=dlt),), diff_step=.02, max_nfev=20, x_scale=[.01, .4, .5, .1])
    k = dict(zip(noms, s.x)); k.update(AR=4.5, pente=3.1, rat=.659, pw=pw, delta=dlt); print("puissance %.0f delta %.1f : cout %.1f " % (pw, dlt, s.cost), " ".join("%s %.4f" % z for z in k.items()))
    print("    ", " ".join("%d/%d:%.0f(%+.1f%%)" % (V, q, t, 100 * t / c - 100) for V, q, c, w in CIB for t in [equilibre(V, q * 24.42, **k)[0]]))
    for bg in (.1, 1.5, 3., 4., 5.): t, q, d = equilibre(0, None, 1130., beta=bg, **k); print("     ralenti %.1f : %.0f lb, %.1f %%" % (bg, t, q / 24.42), end=" ;")
    print(); sys.stdout.flush()
