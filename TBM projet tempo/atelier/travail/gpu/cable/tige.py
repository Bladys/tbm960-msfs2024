# -*- coding: utf-8 -*-
"""Equilibre d'un cable lourd et souple (tige elastique inextensible) pose sur le sol : flexion + poids + contact + frottement. scipy, hors de Blender.
Inconnues : les tangentes unitaires de N troncons de longueur h ; positions = somme des tangentes. Longueurs en pouces, poids = 1 par pouce, raideur EI = LC**3."""
import numpy as np
from scipy.optimize import minimize


class Tige:
    def __init__(s, X, LC=14.0, r=.63, mu=.6, eps=.25):
        X = np.asarray(X, float); s.n = len(X) - 1; s.h = float(np.linalg.norm(np.diff(X, axis=0), axis=1).mean()); s.X0 = X[0].copy(); s.EI = LC ** 3; s.r = r; s.mu = mu; s.eps = eps; s.T = np.diff(X, axis=0); s.T /= np.linalg.norm(s.T, axis=1)[:, None]; s.ref = X.copy(); s.pose_ = X[:, 1] < r + .1; s.obst = None; s.Ta = s.T[0].copy(); s.Tb = s.T[-1].copy(); s.Xb = X[-1].copy(); s.lam = np.zeros(3); s.prox = 0.0; s.kg = 600.0

    def pos(s, T): return np.vstack([s.X0, s.X0 + s.h * np.cumsum(T, 0)])

    def energie(s, q):
        Q = q.reshape(-1, 3); l = np.linalg.norm(Q, axis=1); T = Q / l[:, None]; X = s.pos(T); g = np.zeros_like(X); E = 0.0
        # poids
        E += s.h * X[:, 1].sum(); g[:, 1] += s.h
        # sol
        p = np.minimum(X[:, 1] - s.r, 0); kg = s.kg; E += .5 * kg * (p ** 2).sum(); g[:, 1] += kg * p
        # frottement des points poses (par rapport a la position precedente)
        if s.mu > 0:
            d = X[:, [0, 2]] - s.ref[:, [0, 2]]; e = np.sqrt((d ** 2).sum(1) + s.eps ** 2); w = s.mu * s.h * s.pose_; E += (w * (e - s.eps)).sum(); g[:, [0, 2]] += (w / e)[:, None] * d
        if s.prox: d = X - s.ref; E += .5 * s.prox * (d ** 2).sum(); g += s.prox * d      # amortissement : reste pres de la position precedente
        if s.obst is not None: eo, go = s.obst(X); E += eo; g += go
        # bout impose
        if s.Xb is not None:
            d = X[-1] - s.Xb; kp = 400.0; E += .5 * kp * d @ d + s.lam @ d; g[-1] += kp * d + s.lam
        # flexion, avec les tangentes imposees aux deux bouts
        k = s.EI / s.h; D = np.diff(T, axis=0); E += .5 * k * (D ** 2).sum(); gT = np.zeros_like(T); gT[1:] += k * D; gT[:-1] -= k * D
        if s.Ta is not None: d = T[0] - s.Ta; E += k * d @ d; gT[0] += 2 * k * d
        if s.Tb is not None: d = T[-1] - s.Tb; E += k * d @ d; gT[-1] += 2 * k * d
        # positions -> tangentes
        S = np.cumsum(g[::-1], 0)[::-1]; gT += s.h * S[1:]; gq = (gT - (gT * T).sum(1)[:, None] * T) / l[:, None]; return E, gq.ravel()

    def resout(s, tours=4, it=1500, tol=.01):
        for k in range(tours):
            m = minimize(s.energie, s.T.ravel(), jac=True, method="L-BFGS-B", options=dict(maxiter=it, maxfun=2 * it, maxcor=30, ftol=1e-13, gtol=1e-6)); Q = m.x.reshape(-1, 3); s.T = Q / np.linalg.norm(Q, axis=1)[:, None]; X = s.pos(s.T)
            if s.Xb is None: break
            d = X[-1] - s.Xb; s.lam = s.lam + 400.0 * d
            if np.linalg.norm(d) < tol and k: break
        s.res = m; return X


def courbure(X, h):
    T = np.diff(X, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; a = np.arccos(np.clip((T[1:] * T[:-1]).sum(1), -1, 1)); return h / np.maximum(a, 1e-9)      # rayon de courbure


def lisse_pts(P, h):
    """courbe passant pres des points, re-echantillonnee au pas h"""
    from scipy.interpolate import CubicSpline
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) ** .5)]; C = CubicSpline(d, P); u = np.linspace(0, d[-1], 4000); Q = C(u); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; n = max(2, int(round(L[-1] / h))); s = np.linspace(0, L[-1], n + 1); return np.stack([np.interp(s, L, Q[:, i]) for i in range(3)], 1), L[-1]
