# -*- coding: utf-8 -*-
"""Segments droits de chaque contour du logo (Douglas-Peucker, puis moindres carres) : aide a la mesure."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from contours import *
V = encre(Image.open(SRC)); C = sorted([c for c in contours(V, 128.0) if abs(aire(c)) > 300], key=lambda c: c[:, 0].min())
NOMS = "arc_gris R R_trou a a_trou avion y s t u d d_trou i i_point o o_trou".split()


def dp(P, tol):
    """indices gardes (ligne ouverte)"""
    g = [0, len(P) - 1]; pile = [(0, len(P) - 1)]
    while pile:
        a, b = pile.pop()
        if b - a < 2: continue
        d = P[b] - P[a]; L = np.hypot(*d); q = P[a + 1:b] - P[a]; e = np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]) / max(L, 1e-9); i = int(e.argmax())
        if e[i] > tol: g.append(a + 1 + i); pile += [(a, a + 1 + i), (a + 1 + i, b)]
    return sorted(g)


for n, c in zip(NOMS, C):
    if len(sys.argv) > 1 and n not in sys.argv[1:]: continue
    k = int(np.argmin(c[:, 0] + c[:, 1])); P = np.vstack([np.roll(c, -k, 0), c[k:k + 1]]); m_ = int(np.argmax(np.hypot(*(P - P[0]).T))); I = sorted(set(dp(P[:m_ + 1], 1.6)) | {m_ + i for i in dp(P[m_:], 1.6)}); print("==", n, len(I) - 1)
    for a, b in zip(I[:-1], I[1:]):
        Q = P[a:b + 1]; L = np.hypot(*(P[b] - P[a]))
        if L < 34: continue
        m = Q[len(Q) // 6: len(Q) - len(Q) // 6]; o = m.mean(0); u = np.linalg.svd(m - o)[2][0]; u = u * np.sign(u @ (P[b] - P[a])); e = np.abs((m - o) @ [u[1], -u[0]]).max(); ang = math.degrees(math.atan2(u[1], u[0]))
        ext = "y=%.1f" % o[1] if abs(u[1]) < .03 else "x(1442)=%.1f x(1181)=%.1f pente %.4f" % (*(o[0] + (y - o[1]) * u[0] / u[1] for y in (1442, 1181)), -u[0] / u[1])
        print("  (%.0f,%.0f)->(%.0f,%.0f) L=%.0f ang=%.1f ec=%.1f  %s" % (*P[a], *P[b], L, ang, e, ext))
