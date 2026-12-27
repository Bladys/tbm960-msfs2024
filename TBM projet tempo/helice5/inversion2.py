# -*- coding: utf-8 -*-
"""Inversion en roulant : poussee selon le calage a 0, 30, 60, 80 kt, air induit f = 1 (cale sur les deux mesures au point fixe)."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/helice5")
from optimise_070 import *
a2 = dict(pales=5, AR=4.5, cd0=.0100, e=.30, thr=.985, ks=1.69, pw=2.); c3 = dict(pales=5, AR=4.5, cd0=.007, e=.29, thr=.955, ks=1.8, pw=3.)
def inv(be, n, f, c, V=0.):
    T = -200.
    for _ in range(300):
        # theorie du disque : debit rho A |V - vi| ; vi = |T| / (2 rho A |V - vi/..|), pris au plus simple : vi = sqrt((V/2)^2 + |T|/(2 rho A)) - V/2 sens contraire
        v = V * kt; vi = (np.sqrt(v * v / 4 + abs(T) / (2 * RHO0 * A)) - v / 2) if v > 0 else np.sqrt(abs(T) / (2 * RHO0 * A))
        t, q, al = pale(P, v - f * vi, n, be, RHO0, c); T = .8 * T + .2 * t
    return T, q / 24.42, al
for nom, c in (("A2", a2),):
    for be in (-6.8, -9.3, -11, -12, -13, -14, -15): print(nom, be, " | ".join("%d kt %5.0f lb %5.1f %% inc %5.1f" % (V, *inv(be, 1900., 1., c, V)) for V in (0, 30, 60, 80)))
