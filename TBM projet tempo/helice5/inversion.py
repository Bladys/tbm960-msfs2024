# -*- coding: utf-8 -*-
"""Inversion au point fixe avec la CFD : l'air traverse l'helice a l'envers. Cale le facteur d'air sur les deux mesures, puis cherche le calage qui donne environ -950 lb."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/helice5")
from optimise_070 import *
k1 = dict(pales=5, AR=4.5, cd0=.0069, e=.70, ks=2., pw=4., thr=.971); a2 = dict(pales=5, AR=4.5, cd0=.0100, e=.30, thr=.985, ks=1.69, pw=2.); c3 = dict(pales=5, AR=4.5, cd0=.007, e=.29, thr=.955, ks=1.8, pw=3.)
def inv(be, n, f, c, V=0.):
    T = -200.
    for _ in range(200):
        vi = np.sqrt(abs(T) / (2 * RHO0 * A)); t, q, al = pale(P, V * kt - f * vi * np.sign(-T), n, be, RHO0, c); T = .7 * T + .3 * t
    return T, q / 24.42, al
for n, m, qm in ((1504, -150, 4.1), (1855, -216, 6.4)): print(n, "mesure", m, qm, "| modele", " ".join("f %.1f : %.0f lb %.1f %%" % (f, *inv(-6.8, n, f, k1)[:2]) for f in (0., .5, 1., 1.3)))
for nom, c in (("A2", a2), ("C", c3)):
    for be in (-6.8, -8, -9.3, -11, -12, -13, -14, -15, -16): print(nom, be, " ".join("f %.1f : %5.0f lb %4.1f %% inc %5.1f |" % (f, *inv(be, 1900., f, c)) for f in (.5, 1., 1.3)))
