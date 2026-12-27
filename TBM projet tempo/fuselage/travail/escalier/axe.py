# -*- coding: utf-8 -*-
"""Cherche l'axe de l'escalier (point, direction, angle) qui laisse la pose deployee inchangee et loge la pose relevee dans la niche de la porte, au-dessus du plancher."""
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/escalier")
import passages as Q
from passages import *
from scipy.optimize import minimize
np.set_printoptions(precision=2, suppress=True, linewidth=200)
E0 = K.E0; tb = K._avance(0)
PT = []
for P, f, t, piv in ((AV[1:12], 8.05, 0, None), (AV[1:12], 7.11, 0, None), (AR[1:14], -8.05, 0, None), (AR[1:14], -7.11, 0, None), (MI, 6.5, tb[0], K.P1), (MI, -6.5, tb[0], K.P1), (BA, 6.6, tb[1], K.P2), (BA, -6.6, tb[1], K.P2)):
    q = h(P, f); q = q if piv is None else F.applique(K.tourne(piv, t), q); PT.append(q)
PT = np.concatenate(PT)
def releve(p):
    u, v, la, ti, th = p; d = np.array([np.sin(np.radians(la)) * np.cos(np.radians(ti)), np.sin(np.radians(ti)), np.cos(np.radians(la)) * np.cos(np.radians(ti))]); A = F.applique(E0, np.array([u, v, 0.])); return F.matrice(A, A + d, th)
def bilan(p, det=False):
    M = releve(p); q = F.applique(M @ E0, PT); lim = F.x_escalier(q[:, 1], q[:, 2]) + .10; e1 = q[:, 0] - lim; e2 = np.where(q[:, 0] < 18.74, -13.70 - q[:, 1], -9.); e3 = 16.6 - q[:, 0]; e4 = np.where(q[:, 0] > 19.4, q[:, 1] - 7.5, q[:, 1] - 8.1); e5 = np.maximum(q[:, 2] + 200.0, -220.2 - q[:, 2])
    if det: return q, e1, e2, e3, e4, e5
    A = F.applique(E0, np.array([[p[0], p[1], 8.05], [p[0], p[1], -8.05]])); piv = A[:, 0] + .42 - F.x_escalier(A[:, 1], A[:, 2]) - .10
    pen = sum((np.maximum(e + .03, 0) ** 2).sum() for e in (e1, e2, e3, e4, e5)) + (np.maximum(piv, 0) ** 2).sum() * 6 + 20 * max(0, -15.75 - (A[:, 1].min()) - .45) ** 2
    return pen
if __name__ == "__main__":
    best = []
    for u0 in np.arange(-1.8, .5, .3):
        for th0 in (130, 138, 146):
            g = lambda p: bilan(np.r_[u0, p]) + .002 * (p[1] - 6.5) ** 2 + .01 * p[2] ** 2
            r = minimize(g, [.9, 6.5, 0, th0], method="Nelder-Mead", options=dict(maxiter=4000, xatol=1e-4, fatol=1e-7)); best.append((g(r.x), u0, *r.x))
    for b in sorted(best)[:14]: print(np.round(b, 3))
