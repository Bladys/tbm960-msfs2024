import sys, time, numpy as np
sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/train"); from boucle import *
from scipy.optimize import minimize
from scipy.interpolate import RegularGridInterpolator
gx, ga = np.linspace(44, 84, 81), np.linspace(-168, -146, 45); XX, AA = np.meshgrid(gx, ga, indexing="ij"); Y = G.peau(XX.ravel(), AA.ravel(), "b", 0)[:, 1].reshape(XX.shape); peau = RegularGridInterpolator((gx, ga), Y, bounds_error=False, fill_value=None)
TS = (.66, .69, .71, .73, .75, .765, .78, .79, .80, .81, .83); MT = [G.etat({**E, "train": t})["JAMBE"] for t in TS]; M1 = G.etat({**E, "train": 1.0})["JAMBE"]
X = np.linspace(50.6, 70.7, 121); XB = np.interp(X, O[:, 0], O[:, 1]) - .05; YB = peau(np.stack([X, XB], 1)); BORD = np.concatenate([np.stack([X, YB + e, XB], 1) for e in (0, .09, .17)])
def mesures(P):
    H = P + MV.BASE; r = 9.0
    for M in MT:
        Q = G.applique(M, H); d = np.linalg.norm(Q[:, None] - BORD[None], axis=2).min(); h = Q[:, 1] - peau(Q[:, [0, 2]]); av = Q[:, 2] - np.interp(Q[:, 0], O[:, 0], O[:, 1]); k = (h > -.12) & (h < .25)
        r = min(r, d if not (k & (av > -.05)).any() else -float((av[k]).max()))
    Q = G.applique(M1, H); return r, float((Q[:, 1] - peau(Q[:, [0, 2]])).min())
def forme(P): d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=1); t = d / l[:, None]; return np.linalg.norm(np.diff(t, axis=0), axis=1) / (.5 * (l[1:] + l[:-1])), l
T0 = MV.TABLE.copy()
REL = np.array([(2.30, .29, 7.07), (2.34, .12, 7.41), (2.44, -.29, 8.06), (2.57, -.83, 8.65), (2.70, -1.40, 8.84), (2.83, -2.05, 8.70), (2.95, -2.63, 8.02), (3.07, -3.13, 6.92), (3.20, -3.53, 5.54), (3.32, -4.03, 4.49), (3.42, -4.53, 3.98)])
def ecart(): P = MV.courbe(.64); e = np.linalg.norm(REL[:, None] - P[None], axis=2).min(1); return e.mean(), e.max()
for L in (13.1, 12.9, 12.7, 12.5): MV.LONGUEUR = L; print("longueur", L, "ecart a la photo b : moyen %.2f maxi %.2f" % ecart())
for L in (13.1, 12.8):
    MV.LONGUEUR = L; t0 = time.time()
    def f(q):
        MV.TABLE[0] = q; P = MV.courbe(0); k, l = forme(P); m, h = mesures(P); return (k ** 2 * .5 * (l[1:] + l[:-1])).sum() + 60 * max(.34 - m, 0) ** 2 + 60 * max(1.22 - h, 0) ** 2 + 400 * (MV._lg(P) - L) ** 2 + 5 * max(k.max() - .8, 0) ** 2 + 2 * (np.maximum(.7 - np.array(q[:2]), 0) ** 2).sum()
    best = None
    for q0 in ([2.65, 2.71, 5.42, -2.66, 4.07, 3.98, -7.13, 5.70], [2.2, 2.4, 4.2, -3.4, 4.2, 4.2, -6.4, 4.6], [1.8, 2.6, 4.6, -3.0, 3.6, 3.4, -5.9, 5.6]):
        r = minimize(f, q0, method="Nelder-Mead", options=dict(maxiter=1500, maxfev=2200, xatol=2e-3, fatol=1e-4, adaptive=True))
        if best is None or r.fun < best.fun: best = r
    MV.TABLE[0] = best.x; P = MV.courbe(0); k, l = forme(P); m, h = mesures(P)
    print("L", L, np.round(best.x, 3).tolist(), "cout %.2f long %.3f rayon mini %.2f jeu bord %.2f hauteur porte %.2f d maxi %.2f u %.2f a %.2f (%.0f s)" % (best.fun, MV._lg(P), 1 / k.max(), m, h, P[:, 2].max(), P[:, 0].min(), P[:, 0].max(), time.time() - t0), flush=True)
