# -*- coding: utf-8 -*-
"""dos.py : dos de faces de la coque vus en premier (transparents dans le jeu), depuis onze yeux, cube de 700 px. Regroupe par ilot."""
import sys; from jours import *
from apercu import image
OEIL = dict(pilote=(11.4, 25.2, -135), jeu=(12.6, 22.3, -142.5), copilote=(-11.4, 25.2, -135), penche_g=(17, 24, -130), penche_d=(3, 23, -131), bas_g=(8, 12, -128), bas_d=(-8, 12, -128), recul=(0, 25, -152), haut=(0, 30, -128), pres_d=(-14, 20, -122), pres_g=(14, 20, -122))
def main():
    Z = np.load("nappes.npz"); I = json.loads(bytes(Z["info"]).decode()); M, ile = [], []
    for k, n in enumerate(I):
        if "%d_b_v" % k in Z.files and n["noeud"] != "COQ_ARRIERE_PROVISOIRE": q = Z["%d_b_q" % k]; M.append(Z["%d_b_v" % k][np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])]); ile += [n["ile"]] * len(M[-1])
    nc = len(ile); V = np.load("voisins.npz")
    for z in sorted({c.split("|")[0] for c in V.files}): M.append(V[z + "|v"][V[z + "|t"]])
    M += [e[0][e[1]] for e in exterieur()]; P = np.load("porte_refonte.npz"); M += [P[k][P[k[:-1] + "t"]] for k in P.files if k.endswith("|v")]; M.append(np.array([[(-20.6, 9.6, -112.3), (20.6, 9.6, -112.3), (20.6, 17.4, -111.5)], [(-20.6, 9.6, -112.3), (20.6, 17.4, -111.5), (-20.6, 17.4, -111.5)]]))
    T = np.concatenate(M).astype(float); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ile = np.array(ile); tot = {}
    for nom, o in OEIL.items():
        o = np.array(o, float); R = {}
        for av, r in (((0, 0, 1), (-1, 0, 0)), ((1, 0, 0), (0, 0, 1)), ((-1, 0, 0), (0, 0, -1)), ((0, 1, 0), (-1, 0, 0)), ((0, -1, 0), (-1, 0, 0)), ((0, 0, -1), (1, 0, 0))):
            K = np.r_[o, av, r, 1.0]; X = image(T, K, 700, 700); i = X[..., 0].astype(int); yy, xx = np.nonzero((i >= 0) & (i < nc)); t = i[yy, xx]; a, r_ = np.array(av, float), np.array(r, float); h = np.cross(r_, a); d = a + r_ * ((xx + .5) / 350 - 1)[:, None] + h * (1 - (yy + .5) / 350)[:, None]; g = (N[t] * d).sum(1) > 0; d /= np.linalg.norm(d, axis=1)[:, None]; p = o + d * X[yy, xx, 3][:, None]
            for k in set(ile[t[g]]): q = p[g][ile[t[g]] == k]; R.setdefault(k, []).append(q)
        L = sorted(((sum(map(len, v)), k, np.concatenate(v)) for k, v in R.items()), key=lambda z: -z[0]); print("==", nom, sum(l[0] for l in L)); [print("   %5d  %-24s x %.1f/%.1f y %.1f/%.1f a %.1f/%.1f" % (n, k, *np.c_[q.min(0), q.max(0)].ravel())) for n, k, q in L[:9]]
main()
