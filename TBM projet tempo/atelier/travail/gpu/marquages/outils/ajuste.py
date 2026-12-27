# -*- coding: utf-8 -*-
"""Ajuste mes traces du logo (sommets a coins arrondis, courbes de Bezier) sur les contours mesures de la source.
Un trace = liste de sommets [x, y, a, b, k] : coin en (x, y), arrondi commence a la distance a avant le coin et finit a la distance b apres, k = tension (0,5523 = quart d'ellipse).
Courbes libres = noeuds [x, y, angle, h1, h2] : tangente en degres (y vers le bas), longueurs des poignees avant et apres ; h = 0 : coin."""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.optimize import least_squares
from contours import *

ICI = os.path.dirname(os.path.abspath(__file__))


def bezier(p0, p1, p2, p3, n): t = np.linspace(0, 1, n + 1)[:, None]; return (1 - t) ** 3 * p0 + 3 * t * (1 - t) ** 2 * p1 + 3 * t * t * (1 - t) * p2 + t ** 3 * p3


def coins(S, n=14):
    """polygone ferme a coins arrondis -> points"""
    S = np.asarray(S, float); m = len(S); P = S[:, :2]; D = np.roll(P, -1, 0) - P; L = np.maximum(np.hypot(*D.T), 1e-6); U = D / L[:, None]; a, b = np.maximum(S[:, 2], 0).copy(), np.maximum(S[:, 3], 0).copy()
    s = b + np.roll(a, -1); f = np.minimum(1, L / np.maximum(s, 1e-9)); b *= f; a *= np.roll(f, 1); O = []
    for i in range(m):
        ui, uo = U[i - 1], U[i]
        if a[i] + b[i] < .3: O.append(P[i][None]); continue
        k = S[i, 4]; O.append(bezier(P[i] - a[i] * ui, P[i] - a[i] * (1 - k) * ui, P[i] + b[i] * (1 - k) * uo, P[i] + b[i] * uo, n))
    return np.concatenate(O)


def libre(N, n=30):
    """courbe ouverte a noeuds [x, y, angle, h1, h2]"""
    O = []
    for p, q in zip(N[:-1], N[1:]):
        u = lambda a: np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]); p0, p3 = np.array(p[:2], float), np.array(q[:2], float); O.append(bezier(p0, p0 + abs(p[4]) * u(p[2]), p3 - abs(q[3]) * u(q[2]), p3, n)[(1 if O else 0):])
    return np.concatenate(O)


def ecarts(P, Q, ferme=True):
    """distance signee de chaque point Q a la ligne brisee P"""
    A = P; B = np.roll(P, -1, 0) if ferme else P[1:]; A = A if ferme else P[:-1]; d = B - A; l2 = np.maximum((d * d).sum(1), 1e-9); w = Q[:, None] - A[None]; t = np.clip((w * d[None]).sum(2) / l2, 0, 1); r = w - t[..., None] * d[None]; e = np.hypot(r[..., 0], r[..., 1]); j = e.argmin(1); i = np.arange(len(Q)); s = np.sign(d[j, 0] * w[i, j, 1] - d[j, 1] * w[i, j, 0]); return e[i, j] * np.where(s == 0, 1, s)


def espace(C, pas=5.0):
    """points espaces de pas pixels le long d'un contour ferme"""
    P = np.vstack([C, C[:1]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; g = s > -1; n = int(s[-1] / pas); u = np.linspace(0, s[-1], n, endpoint=False); return np.stack([np.interp(u, s, P[:, i]) for i in (0, 1)], 1)


def ajuste(S, C, fixes=(), poids_coin=.1, rayon=16.0, tours=60, prior=.02):
    """S : sommets initiaux ; C : contour mesure ; fixes : (indice, colonne) gardes. Rend S ajuste et les ecarts restants hors des coins vifs."""
    S = np.asarray(S, float); Q = espace(C); m = len(S); libre_ = np.ones((m, 5), bool)
    for i in range(m):
        if S[i, 2] + S[i, 3] == 0: libre_[i, 2:] = False
    for i, j in fixes: libre_[i, j] = False
    x0 = S[libre_]; ech = np.tile([1, 1, 1, 1, .02], (m, 1))[libre_]; vifs = S[S[:, 2] + S[:, 3] < 12][:, :2]

    def monte(x): T = S.copy(); T[libre_] = x * ech; return T

    def pw(T):
        v = T[(S[:, 2] + S[:, 3]) < 12][:, :2]; d = np.hypot(*(Q[:, None] - v[None]).transpose(2, 0, 1)).min(1) if len(v) else np.full(len(Q), 1e9); return np.where(d < rayon, poids_coin, 1.0)

    def f(x):
        T = monte(x); P = coins(T); e = ecarts(P, Q) * pw(T); R = P[::3]; e2 = ecarts(np.vstack([C[::3]]), R); v = T[(S[:, 2] + S[:, 3]) < 12][:, :2]; d = np.hypot(*(R[:, None] - v[None]).transpose(2, 0, 1)).min(1) if len(v) else np.full(len(R), 1e9); e2 = np.abs(e2) * np.where(d < rayon, 0, .3)
        k = T[:, 4]; return np.r_[e, np.pad(e2, (0, max(0, 0))), prior * (x - x0 / ech)]
    n0 = len(f(x0 / ech))

    def g(x):
        r = f(x); return r[:n0] if len(r) >= n0 else np.pad(r, (0, n0 - len(r)))
    lo = np.tile([-np.inf, -np.inf, 0, 0, .30], (m, 1))[libre_] / ech; hi = np.tile([np.inf, np.inf, np.inf, np.inf, .95], (m, 1))[libre_] / ech; r = least_squares(g, np.clip(x0 / ech, lo + 1e-6, hi - 1e-6), bounds=(lo, hi), method="trf", max_nfev=tours, x_scale=1.0, diff_step=1e-4, loss="soft_l1", f_scale=2.0); T = monte(r.x); P = coins(T); e = ecarts(P, Q); w = pw(T); return T, e[w == 1], e
