# -*- coding: utf-8 -*-
"""Cherche la pose finale de l'issue : posee a plat sur les assises, en equilibre stable (centre de gravite le plus bas, trois appuis), champ de hauteur des pieces fixes au pas de .1 in."""
import sys, time, numpy as np
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/"; sys.path.insert(0, D)
import chemin as C, mouv_fus_vitrage as M, cotes_fuselage as F
from scipy.optimize import minimize
g_ = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith(".npz") else "cabine_geo_int.npz"; C.Z = np.load(D + g_)
H0, H1, PH = np.array([-24.0, -208.0]), np.array([24.0, -168.0]), .1; NH = np.round((H1 - H0) / PH).astype(int) + 1


def relief(noms, ymax=20.0, bas=False):
    """hauteur du dessus des pieces (ou du dessous, bas=True) sur une grille (x, a)"""
    H = np.full(NH, -99.0 if not bas else 99.0)
    for n in noms:
        V, T = C.Z[n + "|V"], C.Z[n + "|T"]; P = V[T]
        m = (P[..., 0].max(1) > H0[0]) & (P[..., 0].min(1) < H1[0]) & (P[..., 2].max(1) > H0[1]) & (P[..., 2].min(1) < H1[1]) & (P[..., 1].min(1) < ymax)
        for t in P[m]:
            q = (t[:, [0, 2]] - H0) / PH; i0, i1 = np.clip(np.floor(q.min(0)).astype(int), 0, NH - 1), np.clip(np.ceil(q.max(0)).astype(int), 0, NH - 1); I, J_ = np.meshgrid(np.arange(i0[0], i1[0] + 1), np.arange(i0[1], i1[1] + 1), indexing="ij")
            a, b, c = q; d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if abs(d) < 1e-9: continue
            u = ((I - a[0]) * (c[1] - a[1]) - (J_ - a[1]) * (c[0] - a[0])) / d; v = ((b[0] - a[0]) * (J_ - a[1]) - (b[1] - a[1]) * (I - a[0])) / d; k = (u >= -.02) & (v >= -.02) & (u + v <= 1.02); y = t[0, 1] + u * (t[1, 1] - t[0, 1]) + v * (t[2, 1] - t[0, 1])
            s = H[i0[0]:i1[0] + 1, i0[1]:i1[1] + 1]; s[k] = np.maximum(s[k], y[k]) if not bas else np.minimum(s[k], y[k])
    return H


def au(H, x, a):
    q = (np.stack([x, a], 1) - H0) / PH; i = np.clip(np.round(q).astype(int), 0, NH - 1); return H[i[:, 0], i[:, 1]]


def points(pas=.35, R=None):
    """tous les points du panneau ouvert (cache rabattu, poignees tirees), dans le repere du panneau"""
    R = M.pose(None, dict(issue=1.0)); P0 = np.linalg.inv(R["ISSUE"]); Q = []
    for g, P in C.mobiles(pas).items(): L = P0 @ R[g]; Q.append(P @ L[:3, :3].T + L[:3, 3])
    return np.concatenate(Q)


if __name__ == "__main__":
    t = time.time(); H = relief([n for n in C.FIXES if n.split("|")[1].startswith(("CABINE_", "ISSUE_CADRE"))]); print("relief %.1f s" % (time.time() - t))
    for x in (-19, -16, -12, -8, -5, 0, 5, 8, 12): print("x %4d : " % x + " ".join("%6.1f" % au(H, np.array([x]), np.array([a]))[0] for a in range(-206, -172, 3)))
    P = points(); print("points", len(P)); cg = P.mean(0)
    X = np.array([1, 0, 0]); O = np.array([0, 6.4, -182.9])
    def pose(b, g, l=0.0): return F.matrice(O, O + X, g) @ F.matrice(M.COIN, M.COIN + np.array([0, 1.0, 0]), l) @ F.matrice(M.PIVOT, M.PIVOT + M.AXE, -b)
    def depose(b, g, xd, av, l=0.0):
        """xd : abscisse de la tranche du bas (la plus a droite), av : bord avant ; rend la matrice et l'altitude du centre"""
        T = pose(b, g, l); Q = P @ T[:3, :3].T + T[:3, 3]; d = np.array([xd - Q[:, 0].min(), 0, av - Q[:, 2].max()]); Q = Q + d; e = Q[:, 1] - au(H, Q[:, 0], Q[:, 2]); i = int(e.argmin()); d[1] = -e[i]; return d, Q + [0, d[1], 0], e - e[i]
    for xd in (-19.6, -18.0, -14.0, -11.0):
        for av in (-178.6,):
            f = lambda p: (lambda r: r[1].mean(0)[1])(depose(p[0], p[1], xd, av)); best = min(((f((b, g)), b, g) for b in range(60, 100, 4) for g in range(-6, 16, 3))); r = minimize(f, best[1:], method="Nelder-Mead", options=dict(xatol=.02, fatol=.002, initial_simplex=np.array([best[1:], (best[1] + 2, best[2]), (best[1], best[2] + 2)])))
            d, Q, e = depose(*r.x, xd, av); k = e < .05; q = Q[k]; print("xd %.1f av %.1f : bascule %.2f assiette %.2f d %s cg %s  x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f" % (xd, av, r.x[0], r.x[1], np.round(d, 2), np.round(Q.mean(0), 1), Q[:, 0].min(), Q[:, 0].max(), Q[:, 1].min(), Q[:, 1].max(), Q[:, 2].min(), Q[:, 2].max()))
            u = np.unique(np.round(q / 1.0), axis=0); print("   appuis (%d) :" % len(q), [tuple(w) for w in u[:14]])
