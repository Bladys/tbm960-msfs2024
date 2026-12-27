# -*- coding: utf-8 -*-
"""Appariement dense entre un rendu et une capture : correlation normalisee par vignette, au centieme de pixel par parabole, avec le tenseur de structure (une arete seule ne compte que dans sa direction normale)."""
import numpy as np


def gris(I): return I @ np.array([.299, .587, .114])


def flou(A, s):
    if s <= 0: return A
    r = int(np.ceil(3 * s)); k = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * s * s)); k /= k.sum(); B = np.pad(A, r, mode="edge"); B = np.apply_along_axis(lambda x: np.convolve(x, k, "valid"), 0, B); return np.apply_along_axis(lambda x: np.convolve(x, k, "valid"), 1, B)


def integrale(A): return np.pad(A.cumsum(0).cumsum(1), ((1, 0), (1, 0)))


def somme(S, y, x, h): return S[y + h + 1, x + h + 1] - S[y - h, x + h + 1] - S[y + h + 1, x - h] + S[y - h, x - h]


def apparie(I, J, masque, h=12, R=8, pas=8, seuil=.75, texture=2e-5, masque_photo=None, couvre=.6, verbeux=True):
    """I : rendu, J : capture (gris). masque : pixels utiles du rendu. Rend tableau (x, y, dx, dy, ncc, l1, l2, angle) : le point (x, y) du rendu se trouve en (x + dx, y + dy) dans la capture ; l1 >= l2 valeurs propres du tenseur, angle de la direction forte"""
    H, W = I.shape; gy, gx = np.gradient(I); Sm, Sxx, Syy, Sxy = integrale(masque.astype(float)), integrale(gx * gx * masque), integrale(gy * gy * masque), integrale(gx * gy * masque); n = (2 * h + 1) ** 2; mp = np.ones_like(I, bool) if masque_photo is None else masque_photo; Sp = integrale((~mp).astype(float)); out = []
    for y in range(h + R + 1, H - h - R - 1, pas):
        for x in range(h + R + 1, W - h - R - 1, pas):
            if not masque[y, x] or somme(Sm, y, x, h) < couvre * n or somme(Sp, y, x, h) > 0: continue
            a, b, c = somme(Sxx, y, x, h) / n, somme(Syy, y, x, h) / n, somme(Sxy, y, x, h) / n; d = np.hypot((a - b) / 2, c); l1, l2 = (a + b) / 2 + d, (a + b) / 2 - d
            if l1 < texture: continue
            m = masque[y - h:y + h + 1, x - h:x + h + 1].astype(float); A = I[y - h:y + h + 1, x - h:x + h + 1]; s = m.sum(); A = (A - (A * m).sum() / s) * m; na = np.sqrt((A * A).sum())
            if na < 1e-6: continue
            Z = J[y - h - R:y + h + R + 1, x - h - R:x + h + R + 1]; V = np.lib.stride_tricks.sliding_window_view(Z, (2 * h + 1, 2 * h + 1)); mu = (V * m).sum((2, 3)) / s; q = (V * A).sum((2, 3)); va = (V * V * m).sum((2, 3)) - s * mu * mu; N = q / (na * np.sqrt(np.maximum(va, 1e-9))); j, i = np.unravel_index(N.argmax(), N.shape)
            if N[j, i] < seuil or j in (0, 2 * R) or i in (0, 2 * R): continue
            G = N[j - 1:j + 2, i - 1:i + 2]; yy, xx = np.mgrid[-1:2, -1:2]; Q = np.c_[np.ones(9), xx.ravel(), yy.ravel(), xx.ravel() ** 2, yy.ravel() ** 2, (xx * yy).ravel()]; k = np.linalg.lstsq(Q, G.ravel(), rcond=None)[0]; Hs = np.array([[2 * k[3], k[5]], [k[5], 2 * k[4]]])
            w, U = np.linalg.eigh(Hs)
            if w[0] > -1e-5: continue
            wi = np.where(w < -1e-5, 1 / w, 0); o = -(U * wi) @ U.T @ k[1:3]
            if np.abs(o).max() > 1.2: o = np.clip(o, -1, 1)
            out.append((x, y, i - R + o[0], j - R + o[1], N[j, i], l1, l2, .5 * np.arctan2(2 * c, a - b), -w[0], -w[1]))
    r = np.array(out)
    if verbeux: print("   %d vignettes" % len(r))
    return r


def equations(r, P, tour=None, rapport=12):
    """Pour chaque vignette : point 3D, position mesuree, et matrice 2x2 racine du poids (directions fiables seulement). Une vignette dont l2 < l1/rapport ne garde que la direction normale a l'arete."""
    X = P[r[:, 1].astype(int), r[:, 0].astype(int)]; uv = np.stack([r[:, 0] + .5 + r[:, 2], r[:, 1] + .5 + r[:, 3]], 1); c, s = np.cos(r[:, 7]), np.sin(r[:, 7]); U1 = np.stack([c, s], 1); U2 = np.stack([-s, c], 1); p2 = np.where(r[:, 6] * rapport > r[:, 5], 1.0, 0.0); L = np.stack([U1, U2 * p2[:, None]], 1); return X, uv, L
