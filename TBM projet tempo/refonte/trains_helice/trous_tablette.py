"""Boucles d'aretes libres (trous) de la tablette, par niveau de detail : contour, taille, place."""
from composantes import composantes
import numpy as np
for niv in (0, 1, 2):
    for c in composantes("TABLETTE", None, niv):
        V, T = c["V"], c["T"]; e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); s = np.sort(e, 1); u, inv, n = np.unique(s, axis=0, return_inverse=True, return_counts=True); b = u[n == 1]
        if not len(b): continue
        # regroupe les aretes libres en boucles
        import collections; G = collections.defaultdict(list)
        for i, j in b: G[i].append(j); G[j].append(i)
        vu = set()
        for d in list(G):
            if d in vu: continue
            P = [d]; vu.add(d); q = [d]
            while q:
                x = q.pop()
                for y in G[x]:
                    if y not in vu: vu.add(y); q.append(y); P.append(y)
            X = V[P]; L = sum(np.linalg.norm(V[i] - V[j]) for i, j in b if i in set(P)); 
            if 3 <= len(P) <= 14 and c["noeud"] in ("TAB_CORPS", "TAB_SUPPORT") and L > .004: print("LOD%d %-12s morceau %5d tri  trou %2d points contour %6.1f mm boite %s centre %s" % (niv, c["noeud"], len(T), len(P), 1e3 * L, (1e3 * np.ptp(X, axis=0)).round(1).tolist(), X.mean(0).round(3).tolist()))
