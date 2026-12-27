import sys, numpy as np
sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train"); from boucle import *
from scipy.optimize import minimize
A, ta = MV.anneau(0); C = MV.PINCE; print("anneau", A, ta, "pince", C, "corde DA %.2f AC %.2f somme %.2f" % (np.linalg.norm(A - MV.DEPART), np.linalg.norm(C - A), np.linalg.norm(A - MV.DEPART) + np.linalg.norm(C - A)))
def forme(P): d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); t = d / l[:, None]; k = np.linalg.norm(np.diff(t, axis=0), axis=1) / (.5 * (l[1:] + l[:-1])); return k, l
T0 = MV.TABLE.copy()
def essai(ligne, v, dmax, umax, q0):
    def f(q):
        MV.TABLE[ligne] = q; P = MV.courbe(v); k, l = forme(P); L = MV._lg(P); b = P[39:]; return (k ** 2 * .5 * (l[1:] + l[:-1])).sum() + 60 * (np.maximum(b[:, 2] - dmax, 0) ** 2).mean() * 10 + 60 * (np.maximum(b[:, 0] - umax, 0) ** 2).mean() * 10 + 400 * (L - MV.LONGUEUR) ** 2 + 5 * np.maximum(k - .85, 0).max() ** 2 + 2 * (np.maximum(.7 - q[:2], 0) ** 2).sum()
    r = minimize(f, q0, method="Nelder-Mead", options=dict(maxiter=6000, maxfev=9000, xatol=1e-3, fatol=1e-5, adaptive=True)); MV.TABLE[ligne] = r.x; P = MV.courbe(v); k, l = forme(P)
    print("ligne", ligne, "->", np.round(r.x, 3).tolist(), "energie %.3f" % r.fun, "long %.3f rayon mini %.2f d maxi %.2f u %.2f a %.2f h du d maxi %.2f" % (MV._lg(P), 1 / k.max(), P[:, 2].max(), P[:, 0].min(), P[:, 0].max(), P[P[:, 2].argmax(), 1])); return r.x

R0 = essai(0, 0, 5.42, 4.35, np.array([2.676, 2.756, 5.013, -3.054, 4.72, 3.657, -7.197, 5.856]))
R1 = essai(1, .1, 6.35, 4.05, .6 * R0 + .4 * T0[1])
R2 = essai(2, .2, 7.10, 3.80, .3 * R1 + .7 * T0[2])
print(np.round(MV.TABLE[:4], 3).tolist())
for v in (0, .02, .05, .08, .1, .13, .15, .2, .25, .3, .35, .4):
    P = MV.courbe(v); k, l = forme(P); print("v %.2f long %.3f rayon mini %.2f d maxi %.2f (h %.2f) u maxi %.2f" % (v, MV._lg(P), 1 / k.max(), P[:, 2].max(), P[P[:, 2].argmax(), 1], P[:, 0].max()))
for t in (.65, .68, .7, .72, .73, .74, .75, .76, .77, .78, .8):
    Q, h, av = jeu(0, t); m = (h > -.30) & (h < .35); print("train %.2f  points a la hauteur de la peau : %3d  avance maxi devant le bord %6.2f" % (t, m.sum(), av[m].max() if m.any() else np.nan))
