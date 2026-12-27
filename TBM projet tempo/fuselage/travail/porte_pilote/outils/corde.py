"""ecart de corde de la moulure du bord de l'embrasure, cote par cote, selon le nombre de points intermediaires"""
from pts25 import *
import numpy as np
def ligne(j, t, dl0=-1.0):
    L = [(j, 1.0)] * len(t) + [((j + 1) % 5, 0.0)] * len(t); dl = np.full(len(L), dl0)
    for _ in range(3): B = Q.bord5(L, dl, dl, 0.0); n = len(t); G = B[:n] * (1 - t[:, None]) + B[n:] * t[:, None]; d = REL(Q.K.point(G, np.full(n, -1.0)))[12]; dl = np.r_[d, d]
    return Q.K.point(G, d), d
for j, nom in enumerate(("bas", "arriere", "haut", "oblique", "avant")):
    P, d = ligne(j, np.linspace(0, 1, 121)); lg = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); R = []
    for n in (1, 2, 3, 4, 5, 6):
        t = np.linspace(0, 1, n + 2); I = np.round(t * 120).astype(int); A = np.stack([np.interp(np.linspace(0, 1, 121), I / 120, P[I, k]) for k in range(3)], 1); R.append(round(float(np.linalg.norm(A - P, axis=1).max()), 3))
    print(nom, "longueur %.1f" % lg, "dl %.2f..%.2f" % (d.min(), d.max()), "ecart de corde pour 1..6 points", R)
