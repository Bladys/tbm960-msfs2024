# -*- coding: utf-8 -*-
"""Ajuste une camera sur les vignettes appariees, repondere (Tukey), rend ecarts."""
import numpy as np, cam


def recale(X, uv, L, p0, libres=None, tukey=2.0, w0=None, tours=15, ancre=None):
    """L : (n, 2, 2), projette l'ecart dans les directions fiables. ancre : liste (indice, valeur, sigma en unite du parametre) en moindres carres."""
    libres = list(range(len(p0))) if libres is None else list(libres); p = np.asarray(p0, float); w0 = np.ones(len(X)) if w0 is None else w0; w = w0.copy(); s = 1.0
    for k in range(tours):
        def f(q):
            e = np.einsum("nij,nj->ni", L, cam.projette(q, X) - uv) * np.sqrt(w)[:, None]; r = e.ravel()
            if ancre: r = np.r_[r, [(q[i] - v) / z * s for i, v, z in ancre]]
            return r
        p, r, J = cam.lm(f, p, libres, 60); e = np.linalg.norm(np.einsum("nij,nj->ni", L, cam.projette(p, X) - uv), axis=1); t = np.clip(e / tukey, 0, 1); w = w0 * (1 - t * t) ** 2; bon = w > .05 * w0
        s = np.sqrt((w * e * e).sum() / max(1, w.sum()))
    nb = (L[bon] ** 2).sum(); C = np.zeros((len(p), len(p))); C[np.ix_(libres, libres)] = np.linalg.pinv(J.T @ J) * (r @ r) / max(1, nb - len(libres)); return p, e, w, C, bon
