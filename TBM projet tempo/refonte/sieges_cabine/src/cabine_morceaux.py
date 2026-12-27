# -*- coding: utf-8 -*-
"""Decoupe CABINE_MESH (tout fusionne) en morceaux relies ; aire, densite, couleur moyenne, boite. Sert a nommer et compter les pieces."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/sieges_cabine/src")
from lumiere import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def morceaux(module="FUSELAGE", noeud="CABINE_MESH", mat="TBM960_CABINE"):
    S = [s for s in charge([module], scene.FERME, lambda n, m: n == noeud and m == mat)]; V = np.concatenate([s["V"] for s in S]); U = np.concatenate([s["UV"] for s in S]); N = np.concatenate([s["N"] for s in S])
    q, inv = np.unique((np.round(V.reshape(-1, 3), 4) * 1e4).astype(np.int64), axis=0, return_inverse=True); J = inv.reshape(-1, 3); a = np.r_[J[:, 0], J[:, 1]]; b = np.r_[J[:, 1], J[:, 2]]; c = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(len(q),) * 2), directed=False)[1][J[:, 0]]
    ar = np.linalg.norm(np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]), axis=1) / 2; e1, e2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; au = abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2 * 4096 ** 2; m = carte(S[0]["alb"]); w = U.mean(1); col = m[(w[:, 1] % 1 * m.shape[0]).astype(int), (w[:, 0] % 1 * m.shape[1]).astype(int)]
    return V, U, N, c, ar, au, col, S
if __name__ == "__main__":
    V, U, N, c, ar, au, col, S = morceaux(); print(len(V), "t", ar.sum().round(2), "m2", c.max() + 1, "morceaux")
    o = np.argsort([-ar[c == k].sum() for k in range(c.max() + 1)])
    for k in o[:110]:
        g = c == k; x = V[g].reshape(-1, 3); print("%5d %6d t %7.3f m2 %5.2f px/mm rvb %-14s x %6.3f..%6.3f y %6.3f..%6.3f z %7.3f..%7.3f" % (k, g.sum(), ar[g].sum(), np.sqrt(au[g].sum() / max(ar[g].sum(), 1e-9)) / 1e3, np.average(col[g], axis=0, weights=ar[g] + 1e-12).round().astype(int), *np.c_[x.min(0), x.max(0)].ravel()))
