# -*- coding: utf-8 -*-
"""quadrilatere articule des marches : P1, P2 sur le limon, B1, B2 bouts de la barre. Forme close (intersection de deux cercles), numpy seul."""
import numpy as np, sys
from scipy.optimize import minimize
M = dict(P1=(7.12, -8.51), P2=(13.59, -17.26), B1=(13.04, -9.28), B2=(18.43, -19.27))
SG = dict(P1=(.25, .15), P2=(.12, .12), B1=(.15, .1), B2=(.15, .1))
def angles(P1, P2, B1, B2, t2):
    """theta1 (deg) pour un tableau theta2 (deg) ; nan si la barre ne peut pas suivre"""
    a, b = np.hypot(*(B1 - P1)), np.hypot(*(B1 - B2)); t = np.radians(t2); r = B2 - P2; Q = np.stack([P2[0] + np.cos(t) * r[0] - np.sin(t) * r[1], P2[1] + np.sin(t) * r[0] + np.cos(t) * r[1]], -1)
    d = Q - P1; D = np.hypot(d[:, 0], d[:, 1]); c = (a * a + D * D - b * b) / (2 * a * D); c = np.where(np.abs(c) <= 1, c, np.nan); g = np.arccos(c); base = np.arctan2(d[:, 1], d[:, 0]); a0 = np.arctan2(*(B1 - P1)[::-1])
    s = 1 if abs(((base[0] + g[0]) - a0 + np.pi) % (2 * np.pi) - np.pi) < abs(((base[0] - g[0]) - a0 + np.pi) % (2 * np.pi) - np.pi) else -1
    x = base + s * g - a0; return np.degrees((x + np.pi) % (2 * np.pi) - np.pi)
if __name__ == "__main__":
    P = {k: np.array(v) for k, v in M.items()}; T = np.linspace(0, 160, 161)
    for n in ("P1 P2", "B1 B2", "P1 B1", "P2 B2"): x, y = n.split(); print(n, "%.2f" % np.hypot(*(P[x] - P[y])))
    s = angles(P["P1"], P["P2"], P["B1"], P["B2"], T); print("mesure brute :", [(int(t), round(float(x), 1)) for t, x in zip(T[::10], s[::10])])
    def cost(x, tf, vis):
        Q = dict(P1=x[:2], P2=x[2:4], B1=x[4:6], B2=x[6:8]); c = sum((((Q[k] - P[k]) / SG[k]) ** 2).sum() for k in Q); s = angles(Q["P1"], Q["P2"], Q["B1"], Q["B2"], np.linspace(0, tf, 60)); n = np.isnan(s).sum()
        return c + 1e4 + 1e3 * n if n else c + ((s[-1] - vis) / 1.) ** 2
    for tf, vis in ((128, 128), (128, 122), (128, 118), (130, 124), (125, 118)):
        best = None
        for k in range(8):
            x0 = np.concatenate([P["P2"] - np.array([5.4, -9.9]), P["P2"], P["B1"], P["B2"]]) + np.random.default_rng(k).normal(0, .05, 8); r = minimize(cost, x0, args=(tf, vis), method="Nelder-Mead", options=dict(maxiter=4000, maxfev=4000, xatol=1e-4, fatol=1e-4)); best = r if best is None or r.fun < best.fun else best
        x = best.x; s = angles(x[:2], x[2:4], x[4:6], x[6:8], np.linspace(0, tf, 60)); print(tf, vis, "cout %.1f" % best.fun, "t1 fin %.1f" % s[-1], *["%s (%.2f %.2f)" % (k, *x[2 * i:2 * i + 2]) for i, k in enumerate(("P1", "P2", "B1", "B2"))], "ecart max %.1f" % np.max(np.abs(np.linspace(0, tf, 60) - s)))
