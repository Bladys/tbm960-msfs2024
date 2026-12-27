# -*- coding: utf-8 -*-
"""camera de la photo XO125 (dessous, deux ailes) sur les 14 plaques de visite rondes, puis position des carenages dans le plan de l'aile"""
import sys, json, math
W0 = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W0 + "commun", W0 + "aile"]
import numpy as np, cotes_aile as G
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
T = G.TRAPPES_RONDES; XA = {round(t[0], 1): t[1] for t in T}
g = {205.1: (2145, 1722), 190.0: (2058, 1812), 162.1: (2138, 1976), 149.9: (2322, 2047), 136.1: (2214, 2127), 124.9: (2401, 2191), 113.6: (2275, 2257), 94.3: (2500, 2369), 93.1: (2333, 2376), 75.1: (2380, 2478), 58.2: (2427, 2575), 41.4: (2476, 2670)}
d = {41.4: (2730, 3044.7), 58.2: (2781.3, 3100.7), 75.1: (2834.7, 3152.7), 93.1: (2893.3, 3208), 94.3: (3056.7, 3203.3), 113.6: (2955.3, 3270), 124.9: (3137.3, 3295.3), 136.1: (3026.7, 3334.7), 149.9: (3204, 3368), 162.1: (3105.3, 3412), 177.2: (3274.7, 3448.7), 190.0: (3188, 3492), 205.1: (3346.7, 3526)}
P, U, S = [], [], []
for s, D in ((1, g), (-1, d)):
    for x, uv in D.items(): P.append((x, float(G.y_bas(np.array([x]), np.array([XA[x]]))[0]), XA[x])); U.append(uv); S.append(s)
P, U, S = np.array(P), np.array(U, float), np.array(S)
def proj(c, Q, s):      # Q : aile gauche (x, y, a) ; s : cote ; c[7], c[8] : fleche de l'aile en vol (pouces au bout, x = 240), gauche et droite
    Q = np.array(Q, float).reshape(-1, 3); s = np.broadcast_to(s, len(Q)); q = Q.copy(); q[:, 1] += np.where(s > 0, c[7], c[8]) * (Q[:, 0] / 240) ** 2; q[:, 0] *= s; q = (q - np.array([0, -20, -150])) @ Ro.from_rotvec(c[:3]).as_matrix().T + [c[3], c[4], math.exp(c[5])]; return np.array([3360, 2240]) + math.exp(c[6]) * q[:, :2] / q[:, 2:3]
def cam_(R0, D): return np.r_[Ro.from_matrix(R0).as_rotvec(), 0, 0, math.log(D), math.log(10.6 * D), 4, 4]
def res(c): return np.r_[((proj(c, P, S) - U)).ravel(), (c[7] - 5) / 1.5, (c[8] - 5) / 1.5, (c[5] - math.log(6000)) / .15]
L = []
for az in range(0, 360, 20):
    for el in (15, 30, 45, 60, 75):
        a, e = math.radians(az), math.radians(el); z = np.array([math.cos(e) * math.cos(a), math.sin(e), math.cos(e) * math.sin(a)])
        for sg in range(0, 360, 30):
            x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x); r = math.radians(sg); X = x * math.cos(r) + y * math.sin(r); Y = np.cross(z, X); c0 = cam_(np.stack([X, Y, z]), 6000); e0 = proj(c0, P, S) - U; e0 -= e0.mean(0); L.append((np.abs(e0).mean(), tuple(c0)))
L.sort(key=lambda q: q[0]); fin = []
for m, c0 in L[:60]:
    r = least_squares(res, c0, x_scale="jac", max_nfev=300); fin.append((r.cost, tuple(r.x)))
fin.sort(key=lambda q: q[0]); print("depart", [round(q[0], 1) for q in L[:4]], "meilleurs", [round(q[0], 1) for q in fin[:6]]); c = np.array(fin[0][1]); r = least_squares(res, c, x_scale="jac", loss="soft_l1", f_scale=2, max_nfev=3000); c = r.x
E = proj(c, P, S) - U; print("ecart moyen %.1f px, max %.1f px ; distance %.0f in, focale %.0f ; fleche %s" % (np.linalg.norm(E, axis=1).mean(), np.linalg.norm(E, axis=1).max(), math.exp(c[5]), math.exp(c[6]), np.round(c[7:9], 1)))
for p, s, e in zip(P, S, E): print("  %+.1f" % (p[0] * s), np.round(e, 1), end=";")
print(); np.save(sys.argv[1], c)
def lire(uv, s, y=None, base=True):
    """(x, a) du point de la peau d'intrados vu au pixel uv ; y : hauteur imposee"""
    p = np.array([113.0, -170.0])
    f = lambda q: (proj(c, [[q[0], float(G.y_bas(np.array([q[0]]), np.array([max(q[1], float(G.a_bf(q[0])) + .3)]))[0]) if y is None else y, q[1]]], s) - uv).ravel()
    return least_squares(f, p, x_scale=[1, 1]).x
if __name__ == "__main__":
    # bord de fuite et base des carenages (points releves)
    for nom, s, L in (("base C gauche, cote fuselage?", 1, [(2560, 2268), (2620, 2250), (2700, 2241), (2760, 2243), (2815, 2248)]), ("BF gauche", 1, [(2500, 1765), (2650, 1990), (2838, 2270), (3000, 2510), (3110, 2675)]), ("BF droite", -1, [(3318, 2995), (3463, 3233), (3480, 3255), (3620, 3488), (3690, 3603)])):
        print(nom, [tuple(np.round(lire(u, s), 2)) for u in L])
    for x in (60, 113.7, 200): print("a_bf", x, round(float(G.a_bf(x)), 2))
