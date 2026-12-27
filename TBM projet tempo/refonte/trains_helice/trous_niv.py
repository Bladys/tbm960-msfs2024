# -*- coding: utf-8 -*-
"""cherche, a chaque niveau de detail, les boucles ouvertes de 3 a 5 aretes et de plus de 60 mm de contour : une face plane qui manque"""
from composantes import *
def boucles(c):
    T = c["T"]; e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); s = np.sort(e, 1); u, inv, n = np.unique(s, axis=0, return_inverse=True, return_counts=True); inv = inv.reshape(-1); b = e[n[inv] == 1]
    if not len(b): return
    G = coo_matrix((np.ones(len(b)), (b[:, 0], b[:, 1])), shape=(len(c["V"]),) * 2); nc, l = connected_components(G, directed=False); q = l[b[:, 0]]
    for k in np.unique(q): g = b[q == k]; V = c["V"]; yield len(g), np.linalg.norm(V[g[:, 0]] - V[g[:, 1]], axis=1).sum(), V[np.unique(g)]
for m in sys.argv[1:]:
    for niv in range(4):
        try: L = composantes(m, None, niv)
        except Exception as ex: print(m, niv, ex); break
        for c in L:
            for n, l, V in boucles(c):
                if 3 <= n <= 5 and l > .06 and len(c["T"]) > 60: print("%-13s niveau %d %-24s piece de %5d t : boucle de %d aretes, contour %4.0f mm, centre %s taille %s mm" % (m, niv, c["noeud"][:24], len(c["T"]), n, 1e3 * l, V.mean(0).round(3), (1e3 * np.ptp(V, axis=0)).round(0)))
