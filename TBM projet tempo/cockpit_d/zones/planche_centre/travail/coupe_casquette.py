# -*- coding: utf-8 -*-
"""coupe_casquette.py : ou la casquette de la zone coque coupe un plan de la planche (lecture seule de coque/travail/nappes.npz)."""
import numpy as np, sys
z = np.load("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/nappes.npz")
import essai, repere as R
E, B = R.PLANS["ecran"], R.PLANS["bandeau"]
def tris(k):
    V = z["%d_b_v" % k]; Q = z["%d_b_q" % k]; T = [(q[0], q[1], q[2]) for q in Q] + [(q[0], q[2], q[3]) for q in Q if q[3] != q[2] and q[3] >= 0]; return V[np.array(T)]
T = np.concatenate([tris(67), tris(68)]); print(len(T), "triangles")
def local(pl, P):
    M = np.linalg.inv(np.array(pl.M(), float).reshape(4, 4)); return P @ M[:3, :3].T + M[:3, 3]
def coupe(pl, n, u0, u1, v0=-1e9, v1=1e9):
    L = local(pl, T.reshape(-1, 3)).reshape(-1, 3, 3); d = L[:, :, 2] - n; S = []
    for t, e in zip(L, d):
        P = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            if (e[i] < 0) != (e[j] < 0): w = e[i] / (e[i] - e[j]); P.append(t[i] + w * (t[j] - t[i]))
        if len(P) == 2:
            p = np.array(P)
            if p[:, 0].max() > u0 and p[:, 0].min() < u1 and p[:, 1].max() > v0 and p[:, 1].min() < v1: S.append(p)
    return S
if __name__ == "__main__":
    print("M ecran", np.round(np.array(E.M(), float), 4).tolist())
    for n in (0.0, -2.5, -7.0):
        for c in (1, -1):
            S = coupe(E, n, *((440, 520) if c > 0 else (-520, -440)), 60, 200); S.sort(key=lambda p: c * p[:, 0].mean())
            print("plan ecran n %.1f, cote %+d" % (n, c)); print("   ", "  ".join("(%.1f %.1f)-(%.1f %.1f)" % (p[0, 0], p[0, 1], p[1, 0], p[1, 1]) for p in S))
