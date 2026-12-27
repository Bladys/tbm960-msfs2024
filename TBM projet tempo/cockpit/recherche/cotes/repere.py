# -*- coding: utf-8 -*-
"""Place du repere P (planche : face des ecrans = plan a=-113.26, axe x=0) dans le repere H du fuselage, par les hublots vus dans la photo F"""
import json, numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as R
from duo import proj
import incruste as I
Z = I.Z
def bord_vitre(nom, k=0):
    """contour de la vitre interieure teintee : boucle de bord la plus proche de l'axe"""
    u, S = I.bords(nom, 40); adj = {}
    for a, b in S: adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    vu, L = set(), []
    for d in adj:
        if d in vu: continue
        c, p = [d], None; vu.add(d); q = d
        while True:
            n = [m for m in adj[q] if m not in vu]
            if not n: break
            q = n[0]; vu.add(q); c.append(q)
        if len(c) > 12: L.append(u[np.array(c)])
    L.sort(key=lambda c: np.abs(c[:, 0]).mean()); return L
PIX = dict(F2=[(182, 2354), (272, 2375), (372, 2398), (452, 2418), (502, 2457), (524, 2502), (530, 2557), (522, 2622), (502, 2692), (472, 2767), (442, 2842), (417, 2942), (402, 3032), (392, 3112), (380, 3202), (357, 3282), (322, 3352), (272, 3417), (222, 3455), (172, 3470), (72, 3494), (5, 3514)],
  F1=[(1132, 2592), (1197, 2612), (1215, 2637), (1212, 2692), (1197, 2762), (1167, 2852), (1137, 2952), (1112, 3062), (1092, 3132), (1067, 3192), (1042, 3222), (1017, 3234), (927, 3259)],
  R1=[(3422, 2564), (3482, 2544), (3412, 2582), (3420, 2632), (3442, 2702), (3472, 2792), (3502, 2882), (3527, 2972), (3547, 3052), (3572, 3132), (3602, 3182), (3642, 3204), (3677, 3212)],
  R2=[(4132, 2352), (4252, 2315), (4422, 2264), (4104, 2387), (4094, 2452), (4104, 2522), (4132, 2612), (4162, 2712), (4202, 2822), (4237, 2932), (4262, 3052), (4280, 3172), (4307, 3262), (4352, 3342), (4412, 3397), (4478, 3428)])
PIV = np.array([0, 13.5, -113.26])
def h2p(t, X):
    """t = rx (rad), ry, rz, dx, dy, da : fait passer un point du repere H au repere P"""
    return (np.asarray(X, float) - PIV - t[3:6]) @ R.from_rotvec(t[:3]).as_matrix().T + PIV
def p2h(t, X): return (np.asarray(X, float) - PIV) @ R.from_rotvec(t[:3]).as_matrix() + PIV + t[3:6]
def dist(q, C):
    A, B = C, np.roll(C, -1, 0); d = B - A; l = (d ** 2).sum(1) + 1e-9; q = np.asarray(q, float); t = np.clip(((q[:, None] - A) * d).sum(2) / l, 0, 1); e = q[:, None] - (A + t[..., None] * d); i = np.linalg.norm(e, axis=2).argmin(1); return e[np.arange(len(q)), i]
if __name__ == "__main__":
    for n in PIX:
        L = bord_vitre("VITRE_HUBLOT_" + n); print(n, [(len(c), c.min(0).round(2).tolist(), c.max(0).round(2).tolist()) for c in L][:4])
