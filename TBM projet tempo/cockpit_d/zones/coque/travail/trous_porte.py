# -*- coding: utf-8 -*-
"""trous_porte.py : avec la porte complete de la refonte ; ce que l'oeil voit qui n'est ni une piece du poste ni une vitre : tole nue de l'exterieur (vert) ou rien (magenta). Cinq yeux, un cube de 700 px par face. Regroupe par endroit vise a 1 m."""
import sys; from jours import *
sys.path.insert(0, "../../../socle"); import lu
from loupe import neuve
E = [e for e in exterieur() if not e[3].startswith('PP_')]; L = coque() + voisins() + [(np.array([(-20.6, 9.6, -112.3), (20.6, 9.6, -112.3), (20.6, 17.4, -111.5), (-20.6, 17.4, -111.5)]), np.array([(0, 1, 2, 3), (3, 2, 1, 0)]), (9, 9, 9))]; n1 = len(L);      # le grand rectangle remplace les ecrans absents de l export
_z = np.load('porte_coin.npz'); L += [(_z[k], _z[k[:-1] + 't'], (180, 180, 170)) for k in _z.files if k.endswith('|v')]; n2 = len(L); L += [(z[0], z[1], z[2]) for z in E]; noms = ["coque"] * n1 + ["porte"] * (n2 - n1) + [e[3] for e in E]
P = lu.Poste(); V, T, G, k = [], [], [], 0
for i, m in enumerate(L):
    v, f = m[0], m[1]; t = f if f.shape[1] == 3 else np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); V.append(v); T.append(t + k); G.append(np.full(len(t), i)); k += len(v)
P.V, P.T, G = np.concatenate(V) * lu.K, np.concatenate(T), np.concatenate(G); bon = np.array([(n in ("coque", "porte")) or n.startswith(("VITRE_PB_D", "VITRE_PB_G", "VITRE_DROITE", "VITRE_PILOTE", "PP_")) for n in noms])
n = 700
for nom, o in dict(pilote=(11.4, 25.2, -135), jeu=(12.6, 22.3, -142.5), copilote=(-11.4, 25.2, -135), penche_g=(17, 24, -130), penche_d=(3, 23, -131), bas=(8, 15, -133), poste_pilote=(11.4, 25.2, -137), poste_porte=(3, 26.5, -141), poste_travers=(-9, 28, -149), photo=(12.76, 21.94, -142.34)).items():
    R = {}; ex = {}
    for F, (p, d, t) in zip(lu.FACES, lu.fragments(P, o, n)):
        tete = np.r_[True, p[1:] != p[:-1]]; p0, t0, d0 = p[tete], t[tete], d[tete]; q = ~bon[G[t0]]; y, x = np.divmod(p0[q], n); X = np.stack([(x + .5) * 2 / n - 1, 1 - (y + .5) * 2 / n, np.ones(len(x))], 1) @ F; X = np.asarray(o) + X * (d0[q] / lu.K)[:, None]
        g = X[:, 2] > -150; vu = [noms[i] for i in G[t0[q]]]
        for c, a, ok, x_ in zip(np.round(X / 3).astype(int).tolist(), vu, g, X):
            if ok: R[(a, *c)] = R.get((a, *c), 0) + 1; ex[(a, *c)] = x_
        plein = np.zeros(n * n, bool); plein[p0] = True; y, x = np.divmod(np.flatnonzero(~plein), n); X = np.stack([(x + .5) * 2 / n - 1, 1 - (y + .5) * 2 / n, np.ones(len(x))], 1) @ F; X = X / np.linalg.norm(X, axis=1)[:, None]
        for c, ok in zip(np.round(X * 10).astype(int).tolist(), (X[:, 2] > -.25) & (X[:, 0] < .35)):
            if ok: R[("RIEN dir", *c)] = R.get(("RIEN dir", *c), 0) + 1
    S = sorted(R.items(), key=lambda z: -z[1]); print("==", nom, sum(R.values()), "pixels"); [print("   %5d  %-26s %s" % (v, k[0], ex[k].round(2).tolist() if k in ex else tuple(i / 10 for i in k[1:]))) for k, v in S[:9]]
