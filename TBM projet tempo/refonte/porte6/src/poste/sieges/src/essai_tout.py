# -*- coding: utf-8 -*-
"""essai_tout.py (sans Blender) : le siege complet, cuir et quincaillerie, dans toutes ses positions, contre la porte pilote refaite, les parois de `coque` et la console ; puis les croisements entre pieces du siege.
python -B essai_tout.py [jour|croise]"""
import sys, os, itertools; sys.dont_write_bytecode = True
SF = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/avion/src/fuselage"; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np, murs, essai_console as EC, construire as K, croise as X
K.finitions(); N = K.siege(); print("un siege", sum(K.tris(n) for n in N), "| rails", sum(K.tris(n) for n in K.rails()), "| masque", sum(K.tris(n) for n in K.masques()), "| casque", sum(K.tris(n) for n in K.casque()), flush=True); quoi = sys.argv[1:] or ["jour", "croise"]
if "jour" in quoi:
    b = np.array([(i, j, 5 - i - j) for i in range(6) for j in range(6 - i)]) / 5.0; S = {n.nom: np.einsum("bk,tkc->tbc", b, X.triangles(n.lots)).reshape(-1, 3) for n in N}
    PA = {c: murs.parois(c) for c in (1, -1)}; CO = {c: EC.console(c) for c in (1, -1)}; sys.path[:0] = [SF, os.path.dirname(SF)]
    import pieces_fus_porte_pilote as M
    for nom, p in S.items():
        q0 = np.stack([p[:, 0] / 25.4 + 12.3, p[:, 1] / 25.4, p[:, 2] / 25.4 - 140], 1); m = {}
        for av in (-125, -60, 0, 35, 70):
            for ha in ((-15, 0, 25) if nom != "SIE_005_01" else (0,)):
                q = q0 + np.array([0, ha / 25.4, av / 25.4]); i, j = ((q[:, 1] - murs.Y0) / murs.P).astype(int), ((q[:, 2] - murs.A0) / murs.P).astype(int); g = (i >= 0) & (j >= 0) & (i < PA[1][0].shape[0]) & (j < PA[1][0].shape[1])
                def met(k, d, e, w):
                    if d < m.get(k, (1e9,))[0]: m[k] = (d, av, ha, np.round(e, 2).tolist(), w)
                for c in (1, -1):
                    B, Q, J = PA[c]; h = g & (q[:, 0] > 17); 
                    if h.any(): d = (B[i[h], j[h]] - q[h, 0]) * 25.4; k = int(d.argmin()); w = Q[i[h][k], j[h][k]]; met("paroi " + "gd"[c < 0], float(d[k]), q[h][k], J[w]["noeud"] if w >= 0 else "-")
                    B, Q, L = CO[c]; h = g & (q[:, 0] < 9)
                    if h.any(): d = (q[h, 0] - B[i[h], j[h]]) * 25.4; k = int(d.argmin()); met("console " + "gd"[c < 0], float(d[k]), q[h][k], L[Q[i[h][k], j[h][k]]])
                h = (q[:, 2] > -148.8) & (q[:, 2] < -113) & (q[:, 0] > 18) & (q[:, 1] > -14) & (q[:, 1] < 30); r = q[h]
                if len(r):
                    for nn, f in (("porte bas", M.f_bas), ("porte haut", M.f_haut)): d = np.concatenate([f(r[a:a + 40000], 1) for a in range(0, len(r), 40000)]) * 25.4; k = int(d.argmin()); met(nn, float(d[k]), r[k], "")
        print(nom, {k: v for k, v in m.items() if v[0] < 60}, flush=True)
if "croise" in quoi:
    L = {}
    for n in N:
        for l in n.lots:
            for c in sorted(set(x.split("#")[0] for x in l["il"])): L.setdefault((n.nom[4:], c), []).append({**l, "f": [f for f, x in zip(l["f"], l["il"]) if x.split("#")[0] == c]})
    T = {k: X.triangles(v) for k, v in L.items()}
    for a, b_ in itertools.combinations(T, 2):
        n, p = X.croise(T[a], T[b_])
        if n: print("%-18s %-20s %-18s %-20s %4d  centre %s  de %s a %s" % (a + b_ + (n, p.mean(0).round(0), p.min(0).round(0), p.max(0).round(0))))
