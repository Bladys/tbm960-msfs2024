# -*- coding: utf-8 -*-
"""Composantes connexes d'un module (sommets soudes a 0,02 mm) : triangles, boite, longueur, epaisseur, est-ce un tuyau ?"""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/avion/src")
import numpy as np
from gltf_np import Modele
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
P = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration/projet/model/"
def soude(X, tol=2e-5):
    q = np.round(X / tol).astype(np.int64); u, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.reshape(-1); Y = np.zeros((len(u), 3)); np.add.at(Y, inv, X); Y /= np.bincount(inv)[:, None]; return Y, inv
def composantes(module, temps=None, niveau=0, exclus=("COLLISION", "CLIC")):
    """liste de dict(module, noeud, mat, V (sommets soudes), T (indices), tri d'origine)"""
    d = Modele(P + "TBM960_%s_LOD%d.gltf" % (module, niveau)); R = []
    par = {}
    for n, (i, k), ma, X, I in d.morceaux(temps):
        if any(e in ma.get("name", "") for e in exclus): continue
        par.setdefault(n, []).append((ma.get("name", ""), X, I))
    for n, L in par.items():
        X = np.concatenate([l[1] for l in L]); o = np.cumsum([0] + [len(l[1]) for l in L]); I = np.concatenate([l[2] + o[k] for k, l in enumerate(L)]); M = np.concatenate([np.full(len(l[2]), k) for k, l in enumerate(L)])
        Y, inv = soude(X); J = inv[I]; ok = (J[:, 0] != J[:, 1]) & (J[:, 1] != J[:, 2]) & (J[:, 2] != J[:, 0]); J = J[ok]; M = M[ok]
        e = np.concatenate([J[:, [0, 1]], J[:, [1, 2]], J[:, [2, 0]]]); G = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(Y), len(Y))); nc, lab = connected_components(G, directed=False); lt = lab[J[:, 0]]
        for c in np.unique(lt):
            g = lt == c; T = J[g]; u, w = np.unique(T, return_inverse=True); w = w.reshape(-1, 3)
            R.append(dict(module=module, noeud=n, mat=L[int(np.bincount(M[g]).argmax())][0], V=Y[u], T=w, no=int(c)))
    return R
def aire(c): V, T = c["V"], c["T"]; return float(np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1).sum() / 2)
def volume(c): V, T = c["V"], c["T"]; m = V.mean(0); return float(abs(np.einsum("ij,ij->i", V[T[:, 0]] - m, np.cross(V[T[:, 1]] - m, V[T[:, 2]] - m)).sum() / 6))
def geodesique(c):
    """les deux bouts par distance le long du maillage"""
    V, T = c["V"], c["T"]; e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); w = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1) + 1e-9; G = coo_matrix((w, (e[:, 0], e[:, 1])), shape=(len(V), len(V))).tocsr()
    # coo additionne les doublons : on reprend le minimum
    a = np.minimum(e[:, 0], e[:, 1]); b = np.maximum(e[:, 0], e[:, 1]); k = np.unique(a * len(V) + b); a, b = k // len(V), k % len(V); w = np.linalg.norm(V[a] - V[b], axis=1) + 1e-9; G = coo_matrix((w, (a, b)), shape=(len(V), len(V))).tocsr()
    d0 = dijkstra(G, directed=False, indices=0); i = int(np.argmax(np.where(np.isfinite(d0), d0, -1))); d1 = dijkstra(G, directed=False, indices=i); j = int(np.argmax(np.where(np.isfinite(d1), d1, -1))); return G, i, j, d1
if __name__ == "__main__":
    for m in sys.argv[1:]:
        L = composantes(m); par = {}
        for c in L: par.setdefault(c["noeud"], []).append(c)
        print("=====", m, len(L), "composantes")
        for n, C in par.items():
            C.sort(key=lambda c: -len(c["T"])); print("--", n, len(C), "composantes", sum(len(c["T"]) for c in C), "triangles")
            for c in C[:14]:
                a, b = c["V"].min(0), c["V"].max(0); print("    %6d t  taille %4.0f x %4.0f x %4.0f mm  centre (%.3f %.3f %.3f)  %s" % (len(c["T"]), *(1e3 * (b - a)), *((a + b) / 2), c["mat"][7:]))
