"""bord entre le creux et la poche : f_creux = 0 et f_poche = 0, trace par le champ"""
from pts25 import *
for a in np.arange(-140, -120, 1.0):
    y = np.arange(-1, 5, .02); x = np.arange(19.5, 25, .02); X_, Y_ = np.meshgrid(x, y, indexing="ij"); P = np.stack([X_.ravel(), Y_.ravel(), np.full(X_.size, a)], 1); c, p = Q.f_creux(P), Q.f_poche(P); f = Q.f_bas(P, 1); k = np.nonzero((np.abs(c) < .03) & (np.abs(p) < .03))[0]
    if len(k): print("a %.0f  x %.2f..%.2f y %.2f..%.2f" % (a, P[k, 0].min(), P[k, 0].max(), P[k, 1].min(), P[k, 1].max()), end=" | ")
