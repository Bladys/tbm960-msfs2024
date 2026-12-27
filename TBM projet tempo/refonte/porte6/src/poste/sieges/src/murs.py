# -*- coding: utf-8 -*-
"""murs.py (sans Blender) : jour entre les flancs du siege et les garnitures de `coque` (travail/nappes.npz), siege dans toutes ses positions.
Chaque paroi est lue en projection sur le plan (a, y) : la plus proche du siege gagne. Le jour est x paroi - x siege, en mm (negatif : le cuir entre dans la garniture).
python murs.py [basses.npz] -> tableau par cote et par position, avec l'endroit le plus serre."""
import sys, json
sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np
from noyau import raster
D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/"; T = D + "sieges/travail/"
A0, A1, Y0, Y1, P = -152.4, -112.0, -15.6, 2.0, .05              # fenetre (pouces) et pas de la grille


def parois(cote):
    """x (valeur absolue) de la garniture la plus proche du siege, sur la grille (y, a), et le nom de la nappe."""
    A = np.load(D + "coque/travail/nappes.npz", allow_pickle=True); J = json.loads(bytes(A["info"].astype(np.uint8)).decode("utf8")); L, H = int((A1 - A0) / P), int((Y1 - Y0) / P); B = np.full(H * L, 99.0); Q = np.full(H * L, -1)
    for i, d in enumerate(J):
        if "%d_b_v" % i not in A: continue
        v, q = A["%d_b_v" % i].astype(float), A["%d_b_q" % i]
        for s in ((1, -1) if d.get("sym") else (1,)):
            w = v * np.array([s * cote, 1, 1.0])
            if w[:, 0].max() < 14 or w[:, 1].min() > Y1 or w[:, 2].max() < A0: continue
            t = np.vstack([q[:, :3], q[:, [0, 2, 3]]]) if q.shape[1] == 4 else q; t = t[(t >= 0).all(1)]; t = t[(w[t][:, :, 0] > 14).all(1)]
            if not len(t): continue
            p = np.stack([(w[:, 2] - A0) / P, (w[:, 1] - Y0) / P], 1); px, k, b1, b2 = raster(p, t, H, L); x = w[t[k, 0], 0] * (1 - b1 - b2) + w[t[k, 1], 0] * b1 + w[t[k, 2], 0] * b2; o = np.argsort(-x); g = x[o] < B[px[o]]; px, x = px[o][g], x[o][g]; np.minimum.at(B, px, x); Q[px[np.abs(B[px] - x) < 1e-9]] = i
    return B.reshape(H, L), Q.reshape(H, L), J


def siege(f, noms=("assise", "dossier", "bras")):
    """Points serres des mailles de cuir, cote exterieur, dans H (x absolu)."""
    A = np.load(f); O = {}
    for n in noms:
        v, q = A[n + "|v"], A[n + "|f"]; t = np.vstack([q[:, :3], q[q[:, 3] >= 0][:, [0, 2, 3]]]); t = t[(v[t][:, :, 0] > 120).any(1)]; b = np.array([(i, j, 6 - i - j) for i in range(7) for j in range(7 - i)]) / 6.0; p = np.einsum("bk,tkc->tbc", b, v[t]).reshape(-1, 3); O[n] = np.stack([p[:, 0] / 25.4 + 12.3, p[:, 1] / 25.4, p[:, 2] / 25.4 - 140], 1)
    return O


def essai(f=T + "basses.npz", bavard=True, positions=(-125, -60, 0, 35, 70), hauteurs=(-15, 0, 25)):
    S = siege(f); R = []
    for c, nom in ((1, "gauche"), (-1, "droite")):
        B, Q, J = parois(c)
        for n, p in S.items():
            for av in positions:
                for ha in hauteurs:
                    q = p + np.array([0, ha / 25.4, av / 25.4]); i, j = ((q[:, 1] - Y0) / P).astype(int), ((q[:, 2] - A0) / P).astype(int); g = (i >= 0) & (j >= 0) & (i < B.shape[0]) & (j < B.shape[1])
                    if not g.any(): continue
                    d = (B[i[g], j[g]] - q[g, 0]) * 25.4; k = int(np.argmin(d)); e = q[g][k]; w = Q[i[g][k], j[g][k]]; R.append((nom, n, av, ha, float(d[k]), e, J[w]["noeud"] + "/" + J[w]["ile"] if w >= 0 else "-"))
    if bavard:
        for r in R: print("%-7s %-8s avance %4d hauteur %3d : %6.1f mm  a x %.2f y %.2f a %.2f  %s" % (*r[:5], *r[5], r[6]))
    return R


if __name__ == "__main__": essai(*(sys.argv[1:2] or [T + "basses.npz"]))
