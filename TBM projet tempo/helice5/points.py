# -*- coding: utf-8 -*-
"""Rassemble les points stables de l'helice du jeu : vitesse, regime, couple, calage, poussee, densite."""
import glob, os, sys, numpy as np
D = "H:/TBM 980/TBM 960/TBM projet tempo/enregistreur/essais_jeu/"
def lis(f):
    L = open(f, encoding="utf-8-sig", errors="replace").read().splitlines()
    while L and L[0].startswith("#"): L.pop(0)
    c = L[0].split(","); k = {n: c.index(n) for n in ("t", "phase", "tas", "np", "ng", "couple", "traction", "pas", "temp", "pression", "alt", "au_sol", "manette", "alpha")}; R = []
    for l in L[1:]:
        m = l.split(",")
        if len(m) != len(c): continue
        try: R.append([float(m[k[n]]) for n in ("t", "tas", "np", "ng", "couple", "traction", "pas", "temp", "pression", "alt", "au_sol", "manette", "alpha")])
        except ValueError: pass
    return np.array(R)
def points(motif, pas=0.4):
    P = []
    for f in sorted(glob.glob(D + motif)):
        A = lis(f)
        if len(A) < 50: continue
        t = A[:, 0]; g = np.arange(t[0] + 1, t[-1] - 1, pas)
        for x in g:
            m = (t > x - .25) & (t < x + .25)
            if m.sum() < 4: continue
            B = A[m]; s = B.std(0)
            if s[2] > 3 or s[4] > 12 or s[5] > 15 or s[6] > .25 or B[:, 2].mean() < 900: continue        # regime, couple, poussee et calage poses
            P.append(B.mean(0))
    return np.array(P)
if __name__ == "__main__":
    A = np.vstack([points("vol_Rays_TBM_960_Complet_1*.csv"), points("decollage_Rays_TBM_960*.csv"), points("tenue_Rays_Essai_H1*.csv"), points("tenue_Rays_Essai_G*.csv")])
    np.save("H:/TBM 980/TBM 960/TBM projet tempo/helice5/points.npy", A); print(len(A), "points")
    for v0, v1 in ((-1, 3), (3, 40), (40, 80), (80, 110), (110, 140), (140, 180), (180, 220), (220, 260), (260, 320)):
        B = A[(A[:, 1] >= v0) & (A[:, 1] < v1)]
        for q0, q1 in ((0, 15), (15, 40), (40, 75), (75, 103)):
            C = B[(B[:, 4] / 24.42 >= q0) & (B[:, 4] / 24.42 < q1)]
            if len(C): print("TAS %4.0f-%4.0f  couple %3.0f-%3.0f : %4d points, tas %5.1f np %6.0f couple %5.1f %% poussee %6.0f pas %5.1f" % (v0, v1, q0, q1, len(C), C[:, 1].mean(), C[:, 2].mean(), C[:, 4].mean() / 24.42, C[:, 5].mean(), C[:, 6].mean()))
