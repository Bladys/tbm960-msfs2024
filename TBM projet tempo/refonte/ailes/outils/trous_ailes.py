# -*- coding: utf-8 -*-
"""trous_niv.py (refonte/trains_helice) sur le dossier model/ d'un essai. usage : python trous_ailes.py <dossier model> [module ...]
Boucles ouvertes de 3 a 5 aretes et de plus de 60 mm de contour, a chaque niveau : une face plane qui manque. Compare avec l'avion 0.7.0 si le second passage le demande (dossier d'origine)."""
import sys, os
T = "H:/TBM 980/TBM 960/TBM projet tempo"; sys.path.insert(0, T + "/refonte/trains_helice")
import numpy as np, composantes as C
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
C.P = sys.argv[1].replace("\\", "/").rstrip("/") + "/"
def boucles(c):
    T_ = c["T"]; e = np.concatenate([T_[:, [0, 1]], T_[:, [1, 2]], T_[:, [2, 0]]]); s = np.sort(e, 1); u, inv, n = np.unique(s, axis=0, return_inverse=True, return_counts=True); inv = inv.reshape(-1); b = e[n[inv] == 1]
    if not len(b): return
    G = coo_matrix((np.ones(len(b)), (b[:, 0], b[:, 1])), shape=(len(c["V"]),) * 2); nc, l = connected_components(G, directed=False); q = l[b[:, 0]]
    for k in np.unique(q): g = b[q == k]; V = c["V"]; yield len(g), np.linalg.norm(V[g[:, 0]] - V[g[:, 1]], axis=1).sum(), V[np.unique(g)]
n0 = {}
for m in sys.argv[2:] or ["AILE_GAUCHE", "AILE_DROITE"]:
    for niv in range(5):
        try: L = C.composantes(m, None, niv)
        except Exception as ex: print(m, niv, ex); break
        k = 0
        for c in L:
            for n, l, V in boucles(c):
                if 3 <= n <= 5 and l > .06 and len(c["T"]) > 60: k += 1; print("%-13s niveau %d %-24s piece de %5d t : boucle de %d aretes, contour %4.0f mm, centre %s taille %s mm" % (m, niv, c["noeud"][:24], len(c["T"]), n, 1e3 * l, V.mean(0).round(3), (1e3 * np.ptp(V, axis=0)).round(0)))
        print("%s niveau %d : %d triangles, %d boucles suspectes" % (m, niv, sum(len(c["T"]) for c in L), k), flush=True)
