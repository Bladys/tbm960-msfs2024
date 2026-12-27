# -*- coding: utf-8 -*-
"""Decrochage du crochet en Z : la barre pivote (delta, degres depuis la position accrochee) et coulisse (e, pouces de retrait). Quel chemin sort de la bouche et du trou sans traverser le tube ? Sans rendu."""
import sys, io, contextlib, inspect, heapq; from unittest.mock import MagicMock; sys.dont_write_bytecode = True; TR = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/"
for m in ("bpy", "bmesh", "mathutils.bvhtree"): sys.modules[m] = MagicMock()
sys.path.insert(0, TR); import mathutils_np; sys.modules["mathutils"] = sys.modules["mathutils.geometry"] = mathutils_np; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/avion/src")
import numpy as np
with contextlib.redirect_stdout(io.StringIO()): import pieces_capot as P
s = inspect.getsource(P._tirant); exec(s.replace("np.array([-c * .36, -.20, .36])", "np.array([-c * .10, -.44, .38])").replace("def _tirant(", "def _tirant2("), P.__dict__)
T = P._tirant2(1); u, L, F, q = T["u"], T["L"], T["F"], T["q"]; o = F - u * L
w = P.tourne_porte(np.array([q, q + T["ax"]]), 1, P.OUVERTURE_PORTE); wax = w[1] - w[0]; wax /= np.linalg.norm(wax); print("pivot (%.2f, %.2f, s %.2f), axe du pivot %s, angle total %.1f, course %.2f" % (o[0], o[1], -3.85 - o[2], wax.round(3), T["ang"], T["course"]))
V = lambda x, y, s_: np.array([x, y, -3.85 - s_]); A, B = V(20.65, 10.60, 65.6), V(21.15, 10.45, 70.9); t = (B - A) / np.linalg.norm(B - A); up = np.array([0, 1., 0]); up -= (up @ t) * t; up /= np.linalg.norm(up); Lo = lambda a, b: A + a * t + b * up
RI, RO, RC, RT = .50, .60, .14, .16
def arrondi(P_, r, n=9):
    R = [P_[0]]
    for i in range(1, len(P_) - 1):
        a, b, c = P_[i - 1], P_[i], P_[i + 1]; d1 = (a - b) / np.linalg.norm(a - b); d2 = (c - b) / np.linalg.norm(c - b); p, q_ = b + d1 * r, b + d2 * r; R += [(1 - s) ** 2 * p + 2 * s * (1 - s) * b + s * s * q_ for s in np.linspace(0, 1, n)]
    return np.array(R + [P_[-1]])
def fin(P_, n=6): return np.concatenate([a + (b - a) * np.linspace(0, 1, n, endpoint=False)[:, None] for a, b in zip(P_[:-1], P_[1:])] + [P_[-1:]])
Z = fin(arrondi(np.array([Lo(-.50, .32), Lo(-.50, -.36), Lo(.74, -.36), Lo(.74, -1.30)]), .30)); print("crochet :", [tuple(np.round([p[0], p[1], -3.85 - p[2]], 2)) for p in (Lo(-.50, .32), Lo(-.50, -.36), Lo(.74, -.36), Lo(.74, -1.30))]); h0, hd = Lo(.74, -.5), (Lo(.74, -1.30) - Lo(.74, -.36)); hd /= np.linalg.norm(hd)
def pose(P_, d, e):
    X = P_ - u * e - o; r = np.radians(d); return o + X * np.cos(r) + np.cross(wax, X) * np.sin(r) + np.outer(X @ wax, wax) * (1 - np.cos(r))
def pen(X, trou=True):
    a = (X - A) @ t; rho = np.linalg.norm(X - A - a[:, None] * t, axis=1); dr = np.maximum(np.maximum(RI - rho, rho - RO), 0); da = np.maximum(-a, 0); dist = np.hypot(dr, da); dedans = (dr == 0) & (da == 0); p = np.where(dedans, RC + np.minimum(np.minimum(rho - RI, RO - rho), a), RC - dist)      # rayon du crochet moins distance a la paroi
    if trou:
        k = X - h0; g = np.linalg.norm(k - (k @ hd)[:, None] * hd, axis=1); near = (np.abs(rho - .55) < .22) & (((X - A) @ up) < 0) & (g < .35); p = np.where(near, np.minimum(p, g + RC - RT), p)
    return np.maximum(p, 0).max()
sens = 1 if pose(Z, 1., 0)[-1][2] > Z[-1][2] else -1; print("sens d'ouverture", sens, "| accroche : penetration avec trou %.3f, sans trou %.3f" % (pen(Z), pen(Z, False)))
D = np.arange(0, 9.01, .1); E = np.arange(0, 2.001, .02); C = np.array([[pen(pose(Z, sens * d, e)) for e in E] for d in D]); libre = np.array([[((pose(Z, sens * d, e) - A) @ t).max() < -.16 for e in E] for d in D])
best = np.full(C.shape, 9.0); prev = {}; best[0, 0] = C[0, 0]; H = [(C[0, 0], 0.0, 0, 0)]; but = None
while H:
    c, l, i, j = heapq.heappop(H)
    if c > best[i, j] + 1e-12: continue
    if libre[i, j]: but = (i, j); break
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)):
        a, b = i + di, j + dj
        if 0 <= a < len(D) and 0 <= b < len(E):
            n = max(c, C[a, b])
            if n < best[a, b] - 1e-12: best[a, b] = n; prev[(a, b)] = (i, j); heapq.heappush(H, (n, l + 1, a, b))
if but:
    R = [but]
    while R[-1] in prev and R[-1] != (0, 0): R.append(prev[R[-1]])
    R = R[::-1]; print("meilleur chemin : penetration maximale %.3f in" % best[but]); print(" ; ".join("%.1f deg / %.2f in (%.2f)" % (D[i], E[j], C[i, j]) for i, j in R[:: max(1, len(R) // 24)] + [R[-1]]))
print("montee seule (delta 0) :", " ".join("%.2f:%.2f" % (E[j], C[0, j]) for j in range(0, 70, 4)))
lis = lambda x: x * x * (3 - 2 * x)
def trajet(nom, fd, fe):
    m = max((pen(pose(Z, sens * T["ang"] * fd(x), T["course"] * fe(x))), x) for x in np.linspace(0, 1, 400)); print("%s : penetration maximale %.2f in a x %.3f" % (nom, *m))
trajet("mouvement actuel (pivot et coulisse ensemble)", lis, lis)
for e1 in (.8, .85, .9, .95, 1.0):
    # d'abord monter de e1, puis tourner en finissant de rentrer
    f = e1 / T["course"]; trajet("monter de %.2f in, puis pivoter et rentrer ensemble" % e1, lambda x: lis(np.clip((x - .25) / .75, 0, 1)), lambda x, f=f: f * lis(np.clip(x / .25, 0, 1)) + (1 - f) * lis(np.clip((x - .25) / .75, 0, 1)))
