# -*- coding: utf-8 -*-
"""Camera a stenope : repere H en pouces (x gauche, y haut, a vers le nez). Parametres : p = (oeil 3, vecteur de rotation 3, f, cx, cy) + k1 facultatif.
Repere image : u vers la droite, v vers le bas, en pixels, centre du pixel (i, j) a (i + .5, j + .5)."""
import numpy as np


def rodrigues(w):
    w = np.asarray(w, float); t = np.linalg.norm(w)
    if t < 1e-12: return np.eye(3)
    k = w / t; K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K


def vers_w(R):
    t = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))
    if t < 1e-9: return np.zeros(3)
    if abs(t - np.pi) < 1e-5:
        S = (R + np.eye(3)) / 2; i = np.argmax(np.diag(S)); v = S[:, i] / np.sqrt(S[i, i]); return v * t
    return np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) * t / (2 * np.sin(t))


def base(oeil, vise, haut=(0, 1, 0)):
    """lignes : droite, bas, avant"""
    a = np.asarray(vise, float) - oeil; a /= np.linalg.norm(a); r = np.cross(a, haut); r /= np.linalg.norm(r); return np.stack([r, -np.cross(r, a), a])


def projette(p, X):
    X = np.atleast_2d(X); R = rodrigues(p[3:6]); C = (X - p[:3]) @ R.T; z = C[:, 2]; x, y = C[:, 0] / z, C[:, 1] / z
    if len(p) > 9: r2 = x * x + y * y; k = 1 + p[9] * r2; x, y = x * k, y * k
    return np.stack([p[7] + p[6] * x, p[8] + p[6] * y], 1)


def profondeur(p, X): return ((np.atleast_2d(X) - p[:3]) @ rodrigues(p[3:6]).T)[:, 2]


def rayon(p, uv):
    """direction unitaire du rayon qui passe par le point image uv"""
    uv = np.atleast_2d(uv); x, y = (uv[:, 0] - p[7]) / p[6], (uv[:, 1] - p[8]) / p[6]
    if len(p) > 9:
        x0, y0 = x.copy(), y.copy()
        for _ in range(20): k = 1 + p[9] * (x * x + y * y); x, y = x0 / k, y0 / k
    d = np.stack([x, y, np.ones(len(x))], 1) @ rodrigues(p[3:6]); return d / np.linalg.norm(d, axis=1)[:, None]


def jac(f, p, e):
    r = f(p); J = np.empty((len(r), len(p)))
    for i in range(len(p)): q = p.copy(); q[i] += e[i]; w = p.copy(); w[i] -= e[i]; J[:, i] = (f(q) - f(w)) / (2 * e[i])
    return r, J


def lm(f, p, libres=None, tours=200, pas=None):
    """Levenberg-Marquardt ; libres : indices des parametres ajustes"""
    p = np.asarray(p, float).copy(); libres = list(range(len(p))) if libres is None else list(libres); e = np.full(len(p), 1e-4) if pas is None else np.asarray(pas, float)
    g = lambda q: f(np.array([q[libres.index(i)] if i in libres else p[i] for i in range(len(p))])); q = p[libres]; e = e[libres]; lam = 1e-3; r, J = jac(g, q, e); c = r @ r
    for _ in range(tours):
        A = J.T @ J; b = J.T @ r
        try: d = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-12), -b)
        except np.linalg.LinAlgError: lam *= 10; continue
        r2 = g(q + d); c2 = r2 @ r2
        if np.isfinite(c2) and c2 < c:
            fin = (c - c2) < 1e-12 * c; q = q + d; lam = max(lam / 5, 1e-12); r, J = jac(g, q, e); c = c2
            if fin: break
        else:
            lam *= 4
            if lam > 1e12: break
    out = p.copy(); out[libres] = q; return out, r, J


def ajuste(P, uv, p0, libres=None, w=None, tukey=None, tours=200):
    """moindres carres, puis repondere si tukey (en pixels) est donne. Rend parametres, ecarts (n, 2), covariance"""
    P, uv = np.asarray(P, float), np.asarray(uv, float); w = np.ones(len(P)) if w is None else np.asarray(w, float); w0 = w.copy(); libres = list(range(len(p0))) if libres is None else list(libres); p = np.asarray(p0, float)
    for k in range(1 if tukey is None else 12):
        f = lambda q: ((projette(q, P) - uv) * np.sqrt(w)[:, None]).ravel(); p, r, J = lm(f, p, libres, tours)
        if tukey is None: break
        e = np.linalg.norm(projette(p, P) - uv, axis=1); t = np.clip(e / tukey, 0, 1); w = w0 * (1 - t * t) ** 2
    e = projette(p, P) - uv; n = (w > 1e-3 * w0.max()).sum() * 2; s2 = (r @ r) / max(1, n - len(libres)); C = np.zeros((len(p), len(p))); C[np.ix_(libres, libres)] = np.linalg.pinv(J.T @ J) * s2; return p, e, C, w
