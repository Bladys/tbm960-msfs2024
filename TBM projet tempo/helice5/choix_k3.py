# -*- coding: utf-8 -*-
"""Reglage suivant : poussee mesuree en jeu avec K2, multipliee par le rapport du modele entre le nouveau reglage et K2. Cible = poussees tirees du manuel."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/helice5")
from optimise_070 import *
K2 = dict(pales=5, AR=4.5, cd0=.0100, e=.30, thr=.985, ks=1.69, pw=2.)
# ecarts mesures en jeu avec K2 (%), a 100 % de couple sauf le premier
ECART = {(0, 69): -3.4, (0, 100): -8.3, (30, 100): -4.5, (50, 100): -4.1, (70, 100): -4.5, (92, 100): -2.6, (106, 100): -1.3, (138, 100): None, (165, 100): None, (200, 100): None, (228, 100): None}
if len(sys.argv) > 1:
    for x in sys.argv[1:]: v, e = x.split("="); ECART[(int(v), 100)] = float(e)
P0 = [(V, q, m) for V, q, m, w in CIB if (V, q) in ECART]; ref = {(V, q): equilibre(V, q * 24.42, **K2)[0] for V, q, m in P0}
print("%-34s" % "K2 mesure", " ".join("%d/%d:%s" % (V, q, "  -  " if ECART[(V, q)] is None else "%+5.1f" % ECART[(V, q)]) for V, q, m in P0))
for n, c in (("e .30 thr 1.01", dict()), ("e .30 thr 1.02", dict(thr=1.02)), ("e .27 thr .985", dict(e=.27, thr=.985)), ("e .27 thr 1.00", dict(e=.27, thr=1.0)), ("e .25 thr .985", dict(e=.25, thr=.985)), ("e .25 thr 1.00", dict(e=.25, thr=1.0)), ("e .25 cd0 .011 thr 1.00", dict(e=.25, cd0=.011, thr=1.0)), ("e .22 cd0 .012 thr .99", dict(e=.22, cd0=.012, thr=.99)), ("J1", dict(cd0=.007, e=.29, thr=.955, ks=1.8, pw=3.))):
    k = dict(K2); k.update(dict(thr=1.01) if not c else c); L = []
    for V, q, m in P0:
        r = equilibre(V, q * 24.42, **k)[0] / ref[(V, q)]; L.append("%d/%d:%s" % (V, q, "x%.3f" % r if ECART[(V, q)] is None else "%+5.1f" % ((1 + ECART[(V, q)] / 100) * r * 100 - 100)))
    s = equilibre(0, None, 1120., beta=4., **k); print("%-34s" % n, " ".join(L), "| ralenti pas 4 : %.0f lb %.1f %%" % (s[0], s[1] / 24.42))
