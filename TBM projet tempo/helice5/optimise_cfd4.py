# -*- coding: utf-8 -*-
import sys, json, numpy as np
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/helice5")
from optimise_cfd import *
noms = ["cd0", "e", "thr"]
def ecarts(x, fixe):
    k = dict(zip(noms, x)); k.update(fixe); L = []
    for V, q, c, w in CIB:
        t, b, d = equilibre(V, q * 24.42, **k); L.append(5. if np.isnan(t) else w * (t / c - 1) * 100 / (2 if q >= 99 else 4))
    return np.array(L)
for pw, ks in ((8., 3.0), (6., 2.7), (4., 2.0)):
    s = least_squares(ecarts, [.0064, .65, .98], bounds=([.004, .2, .9], [.03, 1.6, 1.15]), args=(dict(AR=4.5, pente=3.1, rat=.659, pw=pw, ks=ks),), diff_step=.02, max_nfev=15, x_scale=[.01, .4, .1])
    k = dict(zip(noms, s.x)); k.update(AR=4.5, pente=3.1, rat=.659, pw=pw, ks=ks); print("decrochage %.1f puissance %.0f : cout %.1f " % (ks, pw, s.cost), " ".join("%s %.4f" % z for z in k.items()))
    print("    ", " ".join("%d/%d:%.0f(%+.1f%%)" % (V, q, t, 100 * t / c - 100) for V, q, c, w in CIB for t in [equilibre(V, q * 24.42, **k)[0]]))
    t, b, d = equilibre(0, 2442, **k); print("     point fixe : calage %.1f, incidence de la pale %.1f deg" % (b, o.forces(d * kt, 1925., b, **k)[2]), end=" ; "); t, b, d = equilibre(60, 2442, **k); print("60 kt : incidence %.1f" % o.forces((60 + d) * kt, 1925., b, **k)[2])
    for n_, al in (("drapeau", 86.1),): print("     couple en drapeau a 500 tr/min : %.0f lb.ft (4 pales actuelles %.0f)" % (o.forces(0, 500., al, **k)[1], o.forces(0, 500., al, pales=4, AR=3.6)[1]))
