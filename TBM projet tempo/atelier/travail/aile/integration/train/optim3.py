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


X = np.linspace(50.6, 70.7, 160); B = np.array([[x, G.peau(np.array([x]), np.array([np.interp(x, O[:, 0], O[:, 1]) - .05]), "b", 0)[0, 1] + e, np.interp(x, O[:, 0], O[:, 1]) - .05] for x in X for e in (0, .09, .17)])
def mini(v=0):
    r = []
    for t in np.arange(.62, .881, .01):
        Q, h, av = jeu(v, t); d = np.linalg.norm(Q[:, None] - B[None], axis=2); i, j = np.unravel_index(d.argmin(), d.shape); devant = ((h > -.1) & (h < .2) & (av > -.05)).any(); r.append((round(float(d[i, j]), 2) * (-1 if devant else 1), round(float(t), 2)))
    return min(r), r
print("avant :", mini()[0])
for dm, um in ((5.42, 4.35), (5.25, 4.45), (5.1, 4.55), (5.0, 4.6)):
    R0 = essai(0, 0, dm, um, np.array([2.676, 2.756, 5.013, -3.054, 4.72, 3.657, -7.197, 5.856])); print("   jeu au bord de l'ouverture (centre du flexible), train .62 a .88 :", mini())
