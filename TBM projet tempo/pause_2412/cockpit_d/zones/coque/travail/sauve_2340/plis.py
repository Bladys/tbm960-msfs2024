# -*- coding: utf-8 -*-
"""plis.py [angle] : replis de la forme haute (mailles voisines dont la normale tourne de plus de 72 degres) et plus grandes cassures le long de la ligne ou commence l'arrondi."""
import sys, math, numpy as np, haut, bas, porte, conges, noyau, io, contextlib
if len(sys.argv) > 1: conges.ANG = math.radians(float(sys.argv[1]))
with contextlib.redirect_stdout(io.StringIO()): haut.tout(); bas.tout(); porte.tout(); conges.tout()
for no, il, v0 in (("COQ_PAROI_D", "vitre_d", 5), ("COQ_PAROI_G", "entourage_porte", 3), ("COQ_PLAFOND", "pb", 3)):
    n = conges.nap(no, il); U, V = n.stations(True); m = V >= v0; V = V[m]; u = U[U <= 2.0]; P = n.f(U, V)[:len(u)]
    N = np.cross(P[1:, :-1] - P[:-1, :-1], P[:-1, 1:] - P[:-1, :-1]); a = np.linalg.norm(N, axis=2); N /= np.maximum(a, 1e-12)[..., None]; ok = lambda x, y: (x > 2e-5) & (y > 2e-5)
    dv = np.degrees(np.arccos(np.clip((N[:, 1:] * N[:, :-1]).sum(2), -1, 1))) * ok(a[:, 1:], a[:, :-1]); du = np.degrees(np.arccos(np.clip((N[1:] * N[:-1]).sum(2), -1, 1))) * ok(a[1:], a[:-1])
    print("%-16s plis %3d %3d  cassures > 25 : %d ; max par U :" % (il, (dv > 72).sum(), (du > 72).sum(), (dv > 25).sum()), " ".join("%.2f:%.0f@%.1f" % (u[k], dv[k].max(), V[dv[k].argmax() + 1]) for k in range(0, len(u) - 1, 6)))
