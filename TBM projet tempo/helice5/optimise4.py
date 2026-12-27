# -*- coding: utf-8 -*-
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/helice5")
from optimise3 import *
noms = ["cd0", "e", "ks", "pw", "thr"]; R_ = {}
for pw_max, thr_max in ((1.6, 1.12), (10, 1.12), (10, 1.18)):
    best = None
    for x0 in ([.012, .5, 2.0, 2, 1.02], [.014, .35, 2.6, 1.7, 1.1], [.012, .4, 3.0, 5, 1.05]):
        x0[3] = min(x0[3], pw_max); c, k = essai(noms, x0, [.006, .15, 1.0, 1.4, .95], [.035, 1.2, 6, pw_max + .001, thr_max], dict(AR=4.5, rat=.659), dit=False)
        if best is None or c < best[0]: best = (c, k)
    k = best[1]; print("cout %.0f " % best[0], " ".join("%s %.3f" % z for z in k.items())); L = [pousse(v * kt, c * C, **k)[0] for v, c, t, w in B]
    print("   arret 15/37/69/100 : %s | 40/60/80 kt : %s | 100 a 260 kt a 100 %% : %s | partiels : %s" % (" ".join("%.0f" % x for x in L[:4]), " ".join("%.0f" % x for x in L[4:7]), " ".join("%+.1f%%" % (100 * (x / b[2] - 1)) for x, b in zip(L, B) if b[0] >= 100 and b[1] == 100), " ".join("%+.0f lb" % (x - b[2]) for x, b in zip(L, B) if b[0] >= 100 and b[1] < 100)))
    # ralenti au sol : pas 0.1, couple du ralenti ; inversion : pas -6.8 ; trainee helice en moulinet
    for n, v, np_, be in (("ralenti sol 1157", 0, 1157, .1), ("1100 tr/min", 0, 1100, .1), ("inversion a l'arret", 0, 1900, -6.8), ("inversion 60 kt", 60, 1900, -6.8), ("petit pas 20.5, 85 kt, 1450", 85, 1450, 20.5)):
        a, b = o.forces(v * kt, np_, be, **k), o.forces(v * kt, np_, be, **BASE); print("      %-28s poussee %6.0f (avant %6.0f)  couple %5.0f (avant %5.0f)" % (n, a[0], b[0], a[1], b[1]))
