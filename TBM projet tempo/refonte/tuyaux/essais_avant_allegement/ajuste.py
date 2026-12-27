# -*- coding: utf-8 -*-
"""Recale le trace 3D d'un tube (points de passage de 'souple') sur ses axes releves au pixel dans plusieurs vues calees : moindres carres, avec un rappel vers le trace de depart."""
from atelier import *
import pieces_alentour as PA
from scipy.optimize import least_squares
S2H = lambda P: np.c_[np.asarray(P, float)[:, :2], -3.85 - np.asarray(P, float)[:, 2]]


def ajuste(nom, P0, vues, fixe=(), rappel=.12, lisse_=.05, dit=True):
    """P0 : points (x, y, s) ; vues : {vue: [(px, py)...]} ; fixe : indices tenus."""
    P0 = np.array(P0, float); libre = [i for i in range(len(P0)) if i not in [j % len(P0) for j in fixe]]; ech = {}
    for v, pts in vues.items():
        c = P0[len(P0) // 2]; q = pix(v, np.array([c, c + [0, .5, 0], c + [.5, 0, 0], c + [0, 0, .5]]))[0]; ech[v] = max(np.linalg.norm(q[1:] - q[0], axis=1)) * 2
    def reste(x, detail=False):
        P = P0.copy(); P[libre] = x.reshape(-1, 3); C = souple(P, .25); R = []; D = {}
        for v, pts in vues.items():
            q = pix(v, C)[0]; a, b = q[:-1], q[1:]; d = b - a; L2 = (d * d).sum(1) + 1e-9; T = np.array(pts, float); r = []
            for t in T:
                u = np.clip(((t - a) * d).sum(1) / L2, 0, 1); e = a + d * u[:, None] - t; k = np.argmin((e * e).sum(1)); n = np.array([-d[k][1], d[k][0]]) / math.sqrt(L2[k]); r.append(math.copysign(np.linalg.norm(e[k]), e[k] @ n) / ech[v])
            R += r; D[v] = r
        d2 = P[2:] - 2 * P[1:-1] + P[:-2]; d20 = P0[2:] - 2 * P0[1:-1] + P0[:-2]
        return D if detail else np.r_[R, rappel * (P - P0).ravel(), lisse_ * (d2 - d20).ravel()]
    x0 = P0[libre].ravel(); s = least_squares(reste, x0, method="trf"); P = P0.copy(); P[libre] = s.x.reshape(-1, 3); A, B = reste(x0, True), reste(s.x, True)
    if dit:
        print(nom); [print("  vue %-5s avant %s\n            apres %s" % (v, " ".join("%+.2f" % r for r in A[v]), " ".join("%+.2f" % r for r in B[v]))) for v in vues]
        print("  points : " + ", ".join("V(%.2f, %.2f, %.2f)" % tuple(p) for p in P) + "\n  deplacement max %.2f" % np.linalg.norm(P - P0, axis=1).max())
    return P


if __name__ == "__main__":
    Q = PA._q2(); L = lambda *p: H2S(PA._l(Q, *p)[None])[0]; c1 = lambda t: H2S((PA.C1 + PA.D1 * t)[None])[0]; b = lambda s: H2S(PA._bas(s)[None])[0]; lb = lambda t: H2S((PA._bas(47.2) + norme(PA._bas(37.4) - PA._bas(47.2)) * t)[None])[0]
    U = {"906": [(248.5, 695), (230.5, 750), (237, 804), (264.5, 850), (316, 884), (353, 887), (460, 853.5), (559, 814), (598, 804)], "874": [(214, 688.5), (196, 725), (194.7, 750), (201, 784), (224, 817.5), (260, 838), (303, 838), (356, 821), (430, 795), (452.5, 788)], "877": [(125, 977), (184, 954)]}
    ajuste("U n131", [c1(3.75), c1(4.5), (18.80, .75, 34.72), (18.98, -.20, 34.78), (18.82, -1.05, 35.35), (18.35, -1.42, 36.55), (17.78, -1.08, 38.20), (17.32, -.38, 40.0), L(0, 0, -9.0), L(0, 0, -8.4)], U, rappel=.10)
    H = {"906": [(1001.5, 137), (901.5, 154), (801.5, 171.5), (750, 184), (650, 203), (577, 219.4), (502.7, 247.3), (472.4, 281.8)], "874": [(828.5, 247.3), (701, 266), (598, 284.8), (501, 299.4), (450, 318), (426, 341.8), (410, 369.7)]}
    ajuste("haut n130", [(4.48, 11.04, 41.9), (5.47, 11.30, 41.25), (6.75, 11.35, 40.4), (8.95, 10.62, 38.0), (10.2, 10.35, 36.95), (11.5, 9.9, 35.95), (12.88, 9.1, 35.38), c1(-3.75), c1(-3.20)], H, fixe=(0, -1), rappel=.10)
    G = {"906": [(1642.4, 551), (1703, 545), (1800, 522), (1900, 506)], "874": [(1104.8, 636), (1199.7, 622), (1298.4, 611.6), (1401.6, 602.6), (1498.4, 599.4), (1595, 598)]}
    ajuste("gros n132", [L(0, 0, 8.70), L(0, 0, 9.4), (21.12, 4.88, 59.6), (21.0, 5.22, 60.75), (20.35, 5.50, 62.35), (19.0, 5.62, 63.45), (17.6, 5.62, 63.85), (16.6, 5.62, 63.95)], G, fixe=(0, 1, -1), rappel=.10)
    E = {"906": [(1112, 1085), (1113.5, 1145), (1107, 1194), (1077.6, 1255.8), (1006, 1331.5), (957.6, 1377)], "874": [(767.4, 1054), (767.4, 1107), (756.5, 1151), (710.6, 1216.5), (667, 1254), (600.6, 1276.5), (537, 1242)]}
    ajuste("coude n134", [L(0, -4.95, 0), (19.42, -3.0, 51.18), (19.62, -4.2, 51.25), (19.82, -5.6, 50.55), (20.0, -6.62, 49.45), (20.12, -6.92, 48.3), lb(0), lb(.6)], E, fixe=(-1,), rappel=.06)
    A = {"874": [(279.4, 1015), (246, 980.6), (224, 949.7), (214, 913), (212, 870), (256.5, 777.6), (271, 742), (294.7, 716)], "906": [(372.7, 1072.7), (309, 775.6)]}
    ajuste("avant n136", [lb(6.55), lb(7.4), (19.70, -3.80, 38.6), (19.30, -3.86, 37.45), (18.72, -3.62, 36.35), (18.28, -2.95, 35.45), (17.85, -2.0, 35.05), (17.35, -.75, 35.10), (16.70, .15, 34.92), (15.55, .60, 34.20), (14.16, .78, 33.45), (12.7, .95, 31.2)], A, fixe=(0, 1, -2, -1), rappel=.08)
