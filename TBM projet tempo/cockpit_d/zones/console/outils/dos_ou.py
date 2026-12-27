# -*- coding: utf-8 -*-
"""dos_ou.py : depuis les yeux du pilote et du copilote, ou voit-on le dos d'une face ? (tampon de profondeur)"""
import sys, numpy as np
from heurts import lit
from cotes import *
P = lit(0); YEUX = {"pilote": (11.4, 25.2, -135.), "copilote": (-11.4, 25.2, -135.), "jeu": (11.4, 27.0, -138.), "assis bas": (11.4, 12., -128.), "derriere": (0., 20., -150.), "photo E": (32.3, 8.1, -136.7), "photo J": (3.9, 6.9, -130.3)}
if len(sys.argv) > 1: YEUX = {k: v for k, v in YEUX.items() if k in sys.argv[1:]}
for nom, e in YEUX.items():
    e = np.array(e); c = np.array([0, -1., -119.]); f = c - e; f /= np.linalg.norm(f); r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); u = np.cross(r, f); F = 2600 if nom == 'photo J' else 3600; W = H = 1700; Z = np.full((H, W), 1e9); B = np.zeros((H, W), bool); K = np.full((H, W), -1); names = [k for k in P if k not in ("CONSOLE_PUITS", "CONSOLE_POMPE", "SOL_003", "SOL_004", "CON_008_LUM", "CON_009_VERRE")]
    for n, k in enumerate(names):
        V, T, _ = P[k]; q = V / MM - e; z = q @ f; x = W / 2 + F * (q @ r) / z; y = H / 2 - F * (q @ u) / z; X = np.stack([x[T], y[T]], -1); s = (X[:, 1, 0] - X[:, 0, 0]) * (X[:, 2, 1] - X[:, 0, 1]) - (X[:, 2, 0] - X[:, 0, 0]) * (X[:, 1, 1] - X[:, 0, 1])
        for t in np.nonzero(np.abs(s) > 1e-9)[0]:
            a, b, g = X[t]; u0, u1, v0, v1 = max(0, int(min(a[0], b[0], g[0]))), min(W - 1, int(max(a[0], b[0], g[0])) + 1), max(0, int(min(a[1], b[1], g[1]))), min(H - 1, int(max(a[1], b[1], g[1])) + 1)
            if u1 < u0 or v1 < v0: continue
            xx, yy = np.meshgrid(np.arange(u0, u1 + 1) + .5, np.arange(v0, v1 + 1) + .5); w1 = ((xx - a[0]) * (g[1] - a[1]) - (g[0] - a[0]) * (yy - a[1])) / s[t]; w2 = ((b[0] - a[0]) * (yy - a[1]) - (xx - a[0]) * (b[1] - a[1])) / s[t]; w0 = 1 - w1 - w2; m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not m.any(): continue
            zz = 1 / (w0 / z[T[t, 0]] + w1 / z[T[t, 1]] + w2 / z[T[t, 2]]); S = Z[v0:v1 + 1, u0:u1 + 1]; m &= zz < S
            S[m] = zz[m]; B[v0:v1 + 1, u0:u1 + 1][m] = s[t] > 0; K[v0:v1 + 1, u0:u1 + 1][m] = n
    vu = K >= 0; print(nom, ": %d pixels de dos sur %d" % ((B & vu).sum(), vu.sum()))
    for n, k in enumerate(names):
        j = B & (K == n)
        if j.sum() > 0:
            v, h = np.nonzero(j); zz = Z[j]; Q = e + zz[:, None] * f + ((h + .5 - W / 2) / F * zz)[:, None] * r - ((v + .5 - H / 2) / F * zz)[:, None] * u; M = I_PONT if k in ("CONSOLE_DESSUS", "CONSOLE_DOS") else np.eye(4); q = app(M, Q); print("   ", k, j.sum(), "de", q.min(0).round(2).tolist(), "a", q.max(0).round(2).tolist(), "milieu", np.median(q, 0).round(2).tolist())
