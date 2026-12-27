# -*- coding: utf-8 -*-
"""Arcs du logo : bord haut et bord bas, courbes de Bezier passant par les deux pointes."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ajuste import *
V = encre(Image.open(SRC))


def bords(C, x0, x1):
    """separe un contour ferme allonge en bord haut et bord bas, pour x0 < x < x1"""
    Q = espace(C, 4.0); Q = Q[(Q[:, 0] > x0) & (Q[:, 0] < x1)]; n = 60; H, B = [], []
    for u, v in zip(np.linspace(x0, x1, n + 1)[:-1], np.linspace(x0, x1, n + 1)[1:]):
        q = Q[(Q[:, 0] >= u) & (Q[:, 0] < v)]
        if len(q) < 2: continue
        m = (q[:, 1].min() + q[:, 1].max()) / 2; e = np.ptp(q[:, 1]); H.append(q[q[:, 1] < m - .1 * e]); B.append(q[q[:, 1] > m + .1 * e])
    return np.concatenate(H), np.concatenate(B)


def fit(N, Q, fixes=()):
    """N : noeuds [x, y, angle, h1, h2] ; premier et dernier points fixes"""
    N = np.asarray(N, float); m = len(N); L = np.ones((m, 5), bool); L[0, :2] = L[-1, :2] = False; L[0, 3] = L[-1, 4] = False
    for i, j in fixes: L[i, j] = False
    ech = np.tile([1, 1, .1, 1, 1], (m, 1))[L]; x0 = N[L] / ech

    def f(x): T = N.copy(); T[L] = x * ech; return ecarts(libre(T, 40), Q, False)
    lo = np.tile([-np.inf, -np.inf, -np.inf, 90, 90], (m, 1)); hi = np.tile([np.inf, np.inf, np.inf, 500, 500], (m, 1))
    for i in (0, m - 1): lo[i, 2], hi[i, 2] = N[i, 2] - 2.5, N[i, 2] + 2.5
    lo, hi = lo[L] / ech, hi[L] / ech; r = least_squares(f, np.clip(x0, lo + 1e-6, hi - 1e-6), bounds=(lo, hi), method="trf", loss="soft_l1", f_scale=1.5, diff_step=1e-4, max_nfev=300); T = N.copy(); T[L] = r.x * ech; e = np.abs(f(r.x)); return T, e


if __name__ == "__main__":
    R = {}
    g = max(contours(V[:1330, :2300], 164.0), key=lambda c: np.ptp(c[:, 0]) if c[:, 1].max() < 1330 and c[:, 0].min() < 400 and c[:, 0].max() < 2290 else 0); print("arc gris, niveau 164 : x %.0f a %.0f" % (g[:, 0].min(), g[:, 0].max()))
    H, B = bords(g, 236, 2100); P0, P1 = (140, 1309), (2182, 853)
    for nom, Q, N in (("gris_haut", H, [[*P0, -44, 0, 330], [760, 874, -24, 280, 300], [1462, 720, 0, 300, 230], [*P1, 17.5, 240, 0]]), ("gris_bas", B, [[*P0, -39, 0, 330], [760, 928, -23, 280, 300], [1520, 769, 0, 300, 230], [*P1, 12.5, 240, 0]])):
        T, e = fit(N, Q); R[nom] = np.round(T, 2).tolist(); print(nom, "ecart moyen %.2f max %.2f" % (e.mean(), e.max())); print(np.round(T, 1))
    r = max(contours(V, 128.0), key=lambda c: np.ptp(c[:, 0]) if 600 < c[:, 1].min() < 700 else 0); H, B = bords(r, 1330, 2290); P0 = (1226, 946.5)
    H2 = r[(r[:, 0] > 2290) & (r[:, 0] < 2530) & (r[:, 1] > 880) & (r[:, 1] < 925)]; B2 = r[(r[:, 0] > 2290) & (r[:, 0] < 2520) & (r[:, 1] > 935) & (r[:, 1] < 972)]
    H = np.vstack([H, H2]); B = np.vstack([B, B2])
    for nom, Q, N in (("rouge_haut", H, [[*P0, -17, 0, 200], [1830, 865, 0, 250, 250], [2536, 921, 7.2, 200, 0]]), ("rouge_bas", B, [[*P0, -13, 0, 200], [1800, 904.5, 0, 250, 250], [2528, 969, 7.4, 200, 0]])):
        T, e = fit(N, Q); R[nom] = np.round(T, 2).tolist(); print(nom, "ecart moyen %.2f max %.2f" % (e.mean(), e.max())); print(np.round(T, 1))
    json.dump(R, open(os.path.join(ICI, "arcs.json"), "w"), indent=0)
