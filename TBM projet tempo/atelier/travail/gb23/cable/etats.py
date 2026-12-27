# -*- coding: utf-8 -*-
"""Forme d'equilibre du cable 28 V, de la fiche au passe-cable : tige elastique lourde, bouts encastres (axe de la fiche, axe du trou). scipy.
Abscisse materielle comptee depuis la fin rigide de la fiche (LF)."""
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gb23/cable")
from commun_cable import *
from scipy.optimize import minimize
import mouv_gb23_cable as C

GUIDE = 1.15                                                                     # le passe-cable depasse de la tole : le cable reste droit jusque la
DEP = G.BOUCHE + GUIDE * G.DIR_BOUCHE; LC = 13.0


def solve(P0, T0, P1, T1, L, X=None, LC=LC, it=3000, plans=()):
    """courbe de longueur L de P0 (tangente T0) a P1 (tangente T1) ; X : depart. Inconnues : tangentes ; bout impose par lagrangien augmente. plans : (normale, d, k) penalites n.x >= d"""
    N = max(36, int(round(L / 1.0))); h = L / N; EI = LC ** 3; k = EI / h
    if X is None: X = np.array([(1 - t) * P0 + t * P1 + np.array([0, -4 * t * (1 - t) * .3 * L, 0]) for t in np.linspace(0, 1, N + 1)])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; X = np.stack([np.interp(np.linspace(0, s[-1], N + 1), s, X[:, i]) for i in range(3)], 1); T = np.diff(X, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; lam = np.zeros(3); kp = 40 * EI / L ** 3 + 40

    def f(q):
        Q = q.reshape(-1, 3); l = np.linalg.norm(Q, axis=1); T = Q / l[:, None]; X = np.vstack([P0, P0 + h * np.cumsum(T, 0)]); g = np.zeros_like(X); E = h * X[:, 1].sum(); g[:, 1] += h; d = X[-1] - P1; E += .5 * kp * d @ d + lam @ d; g[-1] += kp * d + lam
        for n, d0, kk in plans: p = np.minimum(X @ n - d0, 0); E += .5 * kk * (p ** 2).sum(); g += kk * p[:, None] * n
        D = np.diff(T, axis=0); E += .5 * k * (D ** 2).sum(); gT = np.zeros_like(T); gT[1:] += k * D; gT[:-1] -= k * D
        d = T[0] - T0; E += k * d @ d; gT[0] += 2 * k * d; d = T[-1] - T1; E += k * d @ d; gT[-1] += 2 * k * d
        S = np.cumsum(g[::-1], 0)[::-1]; gT += h * S[1:]; return E, ((gT - (gT * T).sum(1)[:, None] * T) / l[:, None]).ravel()
    for tour in range(30):
        m = minimize(f, T.ravel(), jac=True, method="L-BFGS-B", options=dict(maxiter=it, maxfun=2 * it, maxcor=30, ftol=1e-14, gtol=1e-7)); Q = m.x.reshape(-1, 3); T = Q / np.linalg.norm(Q, axis=1)[:, None]; X = np.vstack([P0, P0 + h * np.cumsum(T, 0)]); d = X[-1] - P1; lam = lam + kp * d
        if np.linalg.norm(d) < .0015: break
    return X, h, np.linalg.norm(d)


def rayon(X, h): T = np.diff(X, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; a = np.arccos(np.clip((T[1:] * T[:-1]).sum(1), -1, 1)); return h / np.maximum(a, 1e-9)


def bouts(v): F = C.fiche(v); return F[:3, 3] + C.LF * F[:3, 2], F[:3, 2], DEP, -G.DIR_BOUCHE


if __name__ == "__main__":
    import time
    for v, LL in ((1.0, (104, 106, 108, 110)), (0.0, (22, 25, 28, 31, 34)), (.12, (24, 28, 32, 36))):
        X = None
        for L in LL:
            t = time.time(); b = bouts(v); X, h, e = solve(*b, L, X); r = rayon(X, h); i = int(np.argmin(X[:, 1])); print("cable %.2f  L %.1f : point bas axe %.0f mm (a %.0f) ; rayon min %.0f mm en %.0f ; a min %.0f, a max %.0f ; ecart %.4f ; %.1f s" % (v, L, X[i, 1] * 25.4, X[i, 2] * 25.4, r.min() * 25.4, X[int(np.argmin(r)) + 1, 2] * 25.4, X[:, 2].min() * 25.4, X[:, 2].max() * 25.4, e, time.time() - t))
