# -*- coding: utf-8 -*-
"""Remplissage des triangles dans l'espace UV : pour chaque texel, numero du triangle qui le couvre (centre du texel). Par lots de triangles de meme taille : rapide et econome."""
import numpy as np


def remplit(UV, n, ids=None, carte=None, sur=None):
    """UV (m, 3, 2) en fraction de texture (u droite, v bas) ; n : taille ; ids : valeur a ecrire (defaut : rang). Rend carte int32 (n, n), -1 = vide.
    sur : fonction(texels deja ecrits) facultative appelee avec (iy, ix, ancien, nouveau) pour reperer les recouvrements."""
    m = len(UV); ids = np.arange(m, dtype=np.int32) if ids is None else np.asarray(ids, np.int32); C = np.full((n, n), -1, np.int32) if carte is None else carte
    q = UV.astype(np.float64) * n - .5; dec = np.floor((UV.astype(np.float64).mean(1))) * n; q -= dec[:, None]                                    # ramene chaque triangle dans la page 0..1
    lo, hi = np.ceil(q.min(1) - 1e-9).astype(int), np.floor(q.max(1) + 1e-9).astype(int); t = np.maximum(hi - lo + 1, 0); ok = (t > 0).all(1); taille = t.max(1); aire = (q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 2, 0] - q[:, 0, 0]) * (q[:, 1, 1] - q[:, 0, 1]); ok &= np.abs(aire) > 1e-9; s0 = 1; s = 2
    while s0 <= n:
        I = np.nonzero(ok & (taille >= s0) & (taille < s))[0]; g = s - 1; oy, ox = np.mgrid[0:g, 0:g]; ox, oy = ox.ravel(), oy.ravel(); lot = max(1, 3000000 // (g * g))
        for d in range(0, len(I), lot):
            k = I[d:d + lot]; X = lo[k, 0:1] + ox; Y = lo[k, 1:2] + oy; a, b, c = q[k, 0], q[k, 1], q[k, 2]; ar = aire[k][:, None]; w1 = ((X - a[:, 0:1]) * (c - a)[:, 1:2] - (Y - a[:, 1:2]) * (c - a)[:, 0:1]) / ar; w2 = ((b - a)[:, 0:1] * (Y - a[:, 1:2]) - (b - a)[:, 1:2] * (X - a[:, 0:1])) / ar; e = -1e-7; m_ = (w1 >= e) & (w2 >= e) & (w1 + w2 <= 1 - e); r, h = np.nonzero(m_); x, y = X[r, h], Y[r, h]; v = ids[k][r]; z = (x >= 0) & (x < n) & (y >= 0) & (y < n); x, y, v = x[z], y[z], v[z]
            if sur is not None: sur(y, x, C[y, x], v)
            C[y, x] = v
        s0 = s; s *= 2
    return C


def etend(C, r):
    """propage les numeros aux texels vides voisins, r passes (8 voisins)"""
    C = C.copy(); n = C.shape[0]
    for _ in range(r):
        V = C < 0
        if not V.any(): break
        N = C.copy()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            S = np.roll(C, (dy, dx), (0, 1)); m = (N < 0) & (S >= 0); N[m] = S[m]
        C = N
    return C
