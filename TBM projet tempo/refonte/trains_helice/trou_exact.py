"""trou de la porte de jambe : sommets, aire, part vraiment ouverte (rayons perpendiculaires et obliques a travers TOUT le train et la porte)"""
from composantes import *
from pbr import *
import numpy as np
for m, N in (("TRAIN_GAUCHE", "PORTE_JAMBE_G"), ("TRAIN_DROIT", "PORTE_JAMBE_D")):
    for niv in range(4):
        for c in composantes(m, None, niv):
            if N not in c["noeud"]: continue
            T = c["T"]; e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); s = np.sort(e, 1); u, inv, n = np.unique(s, axis=0, return_inverse=True, return_counts=True); inv = inv.reshape(-1); b = e[n[inv] == 1]
            if not len(b): continue
            G = coo_matrix((np.ones(len(b)), (b[:, 0], b[:, 1])), shape=(len(c["V"]),) * 2); nc, l = connected_components(G, directed=False); q = l[b[:, 0]]
            for k in np.unique(q):
                g = b[q == k]
                if len(g) != 3: continue
                V = c["V"][np.unique(g)]; cot = np.sort(np.linalg.norm(V - np.roll(V, 1, 0), axis=1)) * 1e3; aire = .5 * np.linalg.norm(np.cross(V[1] - V[0], V[2] - V[0])) * 1e6
                if cot[-1] > 20: print(m, "niveau", niv, "cotes mm", cot.round(1), "aire mm2 %.0f" % aire, "hauteur mm %.1f" % (2 * aire / cot[-1]), V.round(4).tolist())
