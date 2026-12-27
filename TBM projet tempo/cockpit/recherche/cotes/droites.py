# -*- coding: utf-8 -*-
"""Droites sur les bords (D et E) ; reprend bord.py avec les images de mire.py"""
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter
from mire import arr
_g = {}
def gris(n):
    if n not in _g: _g[n] = arr(n).astype(np.float32).mean(2)
    return _g[n]
def lit(n, P, s=0.0):
    A = gris(n); x0 = int(max(0, P[..., 0].min() - 8)); y0 = int(max(0, P[..., 1].min() - 8)); x1 = int(P[..., 0].max() + 9); y1 = int(P[..., 1].max() + 9); G = A[y0:y1, x0:x1].astype(float)
    if s: G = gaussian_filter(G, s)
    return map_coordinates(G, [P[..., 1] - .5 - y0, P[..., 0] - .5 - x0], order=1, mode="nearest")
def droite(n, p, q, w=5., mode="creux", s=.8, courbe=1, bavard=True, marge=.0):
    """mode : creux (ligne sombre), crete (ligne claire), + (la valeur monte vers la gauche du sens p->q dans l'image), - (elle descend)"""
    p, q = np.asarray(p, float), np.asarray(q, float); p, q = p + marge * (q - p), q - marge * (q - p); L = np.linalg.norm(q - p); u = (q - p) / L; nn = np.array([-u[1], u[0]]); m = int(max(12, min(400, L))); t = np.linspace(0, L, m); e = np.arange(-w - 2, w + 2.01, .2)
    P = p + t[:, None, None] * u + e[None, :, None] * nn; V = lit(n, P, s)
    if mode == "creux": V = -V
    elif mode in "+-": V = np.gradient(V, .2, axis=1) * (1 if mode == "+" else -1)
    fen = (e >= -w) & (e <= w); k = np.where(fen, V, -1e9).argmax(1); base = np.percentile(V, 30, axis=1) if mode in ("creux", "crete") else np.zeros(m); mx = V[np.arange(m), k] - base; k = np.clip(k, 3, len(e) - 4)
    G = np.maximum(np.array([V[i, k[i] - 3:k[i] + 4] for i in range(m)]) - base[:, None], 0) + 1e-6; d = (G * e[k[:, None] + np.arange(-3, 4)]).sum(1) / G.sum(1); ok = mx > .4 * np.median(mx)
    # consensus : meilleure droite parmi des couples tires au sort
    rng = np.random.default_rng(1); best = (0, None); I = np.where(ok)[0]
    for _ in range(300):
        i, j = rng.choice(I, 2, replace=False)
        if abs(t[i] - t[j]) < .25 * L: continue
        c = np.polyfit(t[[i, j]], d[[i, j]], 1); r = np.abs(d - np.polyval(c, t)); s_ = ((r < .6) & ok).sum()
        if s_ > best[0]: best = (s_, c)
    c = best[1]; ok2 = ok & (np.abs(d - np.polyval(c, t)) < .8)
    for _ in range(5): c = np.polyfit(t[ok2], d[ok2], courbe); r = d - np.polyval(c, t); ok2 = ok & (np.abs(r) < max(.5, 2.5 * 1.48 * np.median(np.abs(r[ok2]))))
    a, b = p + nn * np.polyval(c, 0), q + nn * np.polyval(c, L); rms = float(np.sqrt((r[ok2] ** 2).mean()))
    if bavard: print("  %s %-5s (%.0f,%.0f)-(%.0f,%.0f) decal %+.2f/%+.2f rms %.2f part %.2f force %.1f" % (n, mode, *p, *q, np.polyval(c, 0), np.polyval(c, L), rms, ok2.mean(), np.median(mx[ok2])))
    return a, b, rms, float(ok2.mean())
def inter(A, B):
    a, b = A[0], A[1]; c, d = B[0], B[1]; M = np.array([b - a, c - d]).T; k = np.linalg.solve(M, c - a); return a + k[0] * (b - a)
def rect(n, C, w=5., mode="creux", marge=.12, bavard=True):
    """C = 4 coins approches dans l'ordre hg, hd, bd, bg ; rend les 4 coins vifs (intersections)"""
    C = [np.asarray(c, float) for c in C]; E = [droite(n, C[i], C[(i + 1) % 4], w, mode, marge=marge, bavard=bavard) for i in range(4)]
    return np.array([inter(E[3], E[0]), inter(E[0], E[1]), inter(E[1], E[2]), inter(E[2], E[3])]), [e[2] for e in E], [e[3] for e in E]
