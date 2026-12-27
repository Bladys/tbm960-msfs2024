# -*- coding: utf-8 -*-
"""Cale (theta, pas, dx, dy) de la pale du modele sur des bords releves ligne par ligne."""
from silh import *
from scipy.optimize import least_squares
def silhouette(V, theta, b, boite, ech, L=None):
    """bord gauche et droit par ligne (px de l'image recadree)"""
    m = masque(V, pale(theta, b, L), PF, boite, ech); return m
def bords_m(V, theta, b, boite, ech, rows, L=None):
    """bords exacts par intersection des aretes projetees avec les lignes"""
    x0, y0, x1, y1 = boite; q = (vproj(V, pale(theta, b, L)) - [x0, y0]) * ech; T = q[PF]; g = np.full(len(rows), np.nan); d = np.full(len(rows), np.nan)
    A = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); ya, yb = A[:, 0, 1], A[:, 1, 1]
    for i, y in enumerate(rows):
        k = (np.minimum(ya, yb) <= y) & (np.maximum(ya, yb) > y); 
        if not k.any(): continue
        t = (y - ya[k]) / (yb[k] - ya[k]); x = A[k, 0, 0] + t * (A[k, 1, 0] - A[k, 0, 0]); g[i], d[i] = x.min(), x.max()
    return g, d
def cale(V, boite, ech, G, D_, th0, b0, libre=(1, 1, 1, 1), L=None, retour=False):
    """G, D_ : listes (y, x) du bord gauche et du bord droit"""
    G, D_ = np.array(G, float).reshape(-1, 2), np.array(D_, float).reshape(-1, 2); f = np.array(libre, bool); p0 = np.array([th0, b0, 0, 0], float)
    def res(v):
        p = p0.copy(); p[f] = v; g, _ = bords_m(V, p[0], p[1], boite, ech, G[:, 0] - p[3], L); _, d = bords_m(V, p[0], p[1], boite, ech, D_[:, 0] - p[3], L); e = np.r_[g + p[2] - G[:, 1], d + p[2] - D_[:, 1]]; return np.nan_to_num(e, nan=30.0)
    r = least_squares(res, p0[f], loss="soft_l1", f_scale=3, diff_step=1e-4, x_scale=np.array([1, 1, 3, 3.])[f]); p = p0.copy(); p[f] = r.x; e = res(r.x); return p, e[:len(G)], e[len(G):]
