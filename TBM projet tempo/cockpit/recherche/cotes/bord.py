# -*- coding: utf-8 -*-
"""Ajuste des droites sur les bords d'une image, au dixieme de pixel ; convention : pixel (i,j) centre en (i+.5, j+.5)"""
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter
_c = {}
def img(n):
    if n not in _c: _c[n] = np.asarray(Image.open("pim/img%s_0.png" % n).convert("RGB"), float)
    return _c[n]
def lit(n, P, canal=None, s=0.0):
    A = img(n); G = A.mean(2) if canal is None else A @ np.asarray(canal, float)
    if s: G = gaussian_filter(G, s)
    return map_coordinates(G, [P[..., 1] - .5, P[..., 0] - .5], order=1, mode="nearest")
def bord(n, p, q, w=3.0, sens=0, canal=None, s=.6, m=None, bavard=False):
    """droite sur le plus fort gradient a moins de w pixels du segment p-q ; sens=+1 : la valeur monte vers la gauche du sens p->q (n = (-dy,dx))"""
    p, q = np.asarray(p, float), np.asarray(q, float); L = np.linalg.norm(q - p); u = (q - p) / L; nn = np.array([-u[1], u[0]]); m = m or max(8, int(L)); t = np.linspace(0, L, m); e = np.arange(-w - 1, w + 1.01, .2)
    P = p + t[:, None, None] * u + e[None, :, None] * nn; V = lit(n, P, canal, s); g = np.gradient(V, .2, axis=1); g = g if sens == 0 else g * sens; g = np.abs(g) if sens == 0 else np.maximum(g, 0)
    g[:, (e < -w) | (e > w)] = 0; k = g.argmax(1); mx = g.max(1); ok = mx > max(1.0, .35 * np.median(mx)); k = np.clip(k, 2, len(e) - 3)
    G = np.array([g[i, k[i] - 2:k[i] + 3] for i in range(m)]) + 1e-9; d = (G * e[k[:, None] + np.arange(-2, 3)]).sum(1) / G.sum(1)
    for _ in range(6):
        c = np.polyfit(t[ok], d[ok], 1); r = d - np.polyval(c, t); sg = max(.12, 1.48 * np.median(np.abs(r[ok]))); ok2 = (np.abs(r) < 2.5 * sg) & (mx > max(1.0, .3 * np.median(mx)))
        if (ok2 == ok).all() or ok2.sum() < 5: break
        ok = ok2
    a = p + nn * np.polyval(c, 0); b = q + nn * np.polyval(c, L); rms = np.sqrt((r[ok] ** 2).mean())
    if bavard: print("  bord %s %s->%s : ecart %.2f / %.2f px, rms %.2f sur %d/%d, force %.1f" % (n, p.round(0), q.round(0), np.polyval(c, 0), np.polyval(c, L), rms, ok.sum(), m, np.median(mx[ok])))
    return a, b, rms, ok.mean()
def inter(A, B):
    a, b = A[0], A[1]; c, d = B[0], B[1]; M = np.array([b - a, c - d]).T; k = np.linalg.solve(M, c - a); return a + k[0] * (b - a)
def centre(n, p, r=4, clair=1, canal=None):
    """barycentre d'une tache claire (clair=1) ou sombre (-1) autour de p"""
    p = np.asarray(p, float)
    for _ in range(4):
        g = np.arange(-r, r + .01, .25); X, Y = np.meshgrid(g, g); P = np.stack([p[0] + X, p[1] + Y], -1); V = lit(n, P, canal) * clair; w = V - np.percentile(V, 60); w = np.maximum(w, 0) * (X ** 2 + Y ** 2 <= r * r); p = np.array([(w * P[..., 0]).sum(), (w * P[..., 1]).sum()]) / w.sum()
    return p
def ligne(n, p, q, w=2.0, clair=-1, canal=None, s=.5, m=None, bavard=False):
    """droite sur le creux (clair=-1) ou la crete (clair=+1) a moins de w pixels du segment p-q"""
    p, q = np.asarray(p, float), np.asarray(q, float); L = np.linalg.norm(q - p); u = (q - p) / L; nn = np.array([-u[1], u[0]]); m = m or max(8, int(L)); t = np.linspace(0, L, m); e = np.arange(-w - 1.5, w + 1.51, .2)
    P = p + t[:, None, None] * u + e[None, :, None] * nn; V = lit(n, P, canal, s) * clair; fen = (e >= -w) & (e <= w); Vf = np.where(fen, V, -1e9); k = Vf.argmax(1); base = np.percentile(V, 30, axis=1); mx = V.max(1) - base
    k = np.clip(k, 3, len(e) - 4); G = np.maximum(np.array([V[i, k[i] - 3:k[i] + 4] for i in range(m)]) - base[:, None], 0) + 1e-6; d = (G * e[k[:, None] + np.arange(-3, 4)]).sum(1) / G.sum(1); ok = mx > max(1.0, .35 * np.median(mx))
    for _ in range(8):
        c = np.polyfit(t[ok], d[ok], 1); r = d - np.polyval(c, t); sg = max(.12, 1.48 * np.median(np.abs(r[ok]))); ok2 = (np.abs(r) < 2.5 * sg) & (mx > max(1.0, .3 * np.median(mx)))
        if (ok2 == ok).all() or ok2.sum() < 5: break
        ok = ok2
    a = p + nn * np.polyval(c, 0); b = q + nn * np.polyval(c, L); rms = np.sqrt((r[ok] ** 2).mean())
    if bavard: print("  ligne %s %s->%s : ecart %.2f / %.2f px, rms %.2f sur %d/%d, force %.1f" % (n, p.round(0), q.round(0), np.polyval(c, 0), np.polyval(c, L), rms, ok.sum(), m, np.median(mx[ok])))
    return a, b, rms, ok.mean()
