"""replis.py : cherche les plis locaux des grandes peaux : aretes interieures dont les deux faces font un angle fort alors que les normales lissees sont continues (donc pli non voulu), groupees par endroit"""
import numpy as np, sys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from rendu import *
MO = sys.argv[1].split(","); MA = sys.argv[2].split(","); SEUIL = float(sys.argv[3]) if len(sys.argv) > 3 else 12
S = Scene(MO, FERME, livree=None, q=16); ma = np.array([p["mat"].replace("TBM960_", "") for p in S.pieces]); no = np.array([p["module"][:7] + ":" + p["noeud"] for p in S.pieces])
g = np.isin(ma[S.M], MA) & (S.C == 0) & (S.A > 1e-10); P = S.P[g]; N = S.N[g]; G = S.G[g]; M = S.M[g]; A = S.A[g]
k = np.round(P.reshape(-1, 3) / 2e-5).astype(np.int64); _, v = np.unique(np.c_[k, np.repeat(M, 3)], axis=0, return_inverse=True); v = v.reshape(-1, 3); n = v.max() + 1
F_ = np.arange(len(v)); C_ = coo_matrix((np.ones(3 * len(v)), (np.repeat(F_, 3), v.ravel())), (len(v), n)).tocsr(); nc, lab = connected_components(C_ @ C_.T, directed=False)
lo = np.full((nc, 3), 9e9); hi = -lo; np.minimum.at(lo, lab, P.min(1)); np.maximum.at(hi, lab, P.max(1)); taille = np.linalg.norm(hi - lo, axis=1); aire = np.bincount(lab, A, nc)
E = np.concatenate([np.sort(v[:, [a, b]], 1) for a, b in ((0, 1), (1, 2), (2, 0))]); fE = np.tile(F_, 3); cE = np.concatenate([np.c_[np.full(len(v), a), np.full(len(v), b)] for a, b in ((0, 1), (1, 2), (2, 0))]); o = np.lexsort((E[:, 1], E[:, 0])); E, fE, cE = E[o], fE[o], cE[o]; s = np.flatnonzero((E[1:] == E[:-1]).all(1)); f0, f1 = fE[s], fE[s + 1]
def nor(f, vid): r = np.zeros((len(f), 3)); [r.__setitem__(v[f, q] == vid, N[f[v[f, q] == vid], q]) for q in range(3)]; return r
a_, b_ = E[s, 0], E[s, 1]; ang = np.degrees(np.arccos(np.clip((G[f0] * G[f1]).sum(1), -1, 1))); cont = ((nor(f0, a_) * nor(f1, a_)).sum(1) > .996) & ((nor(f0, b_) * nor(f1, b_)).sum(1) > .996); gr = (taille[lab[f0]] > .3)
X = np.zeros((n, 3)); X[v.ravel()] = P.reshape(-1, 3); L = np.linalg.norm(X[a_] - X[b_], axis=1); mil = (X[a_] + X[b_]) / 2
# courbure normale attendue : angle par mm en travers de l'arete (hauteur des deux triangles) ; un vrai arrondi serre a des triangles etroits, un pli a des angles forts et des voisins plats
h = np.minimum(A[f0], A[f1]) * 2 / np.maximum(L, 1e-9); q = (ang > SEUIL) & cont & gr & (L > .002); print("aretes", len(s), "fortes", q.sum())
if q.any():
    T_ = cKDTree(mil[q]); nc2, l2 = connected_components(T_.sparse_distance_matrix(T_, .03).tocsr(), directed=False); r = []
    for c in range(nc2):
        i = np.flatnonzero(q)[l2 == c]; r.append((len(i), L[i].sum(), ang[i].max(), mil[i].mean(0), mil[i].min(0), mil[i].max(0), ma[M[f0[i[0]]]], no[M[f0[i[0]]]], taille[lab[f0[i[0]]]]))
    r.sort(key=lambda z: -z[0] * z[2])
    for z in r[:int(sys.argv[4]) if len(sys.argv) > 4 else 40]: print("%4d aretes %6.2f m  max %5.1f deg  centre (%6.2f %6.2f %7.2f)  boite %4.0f x %4.0f x %4.0f mm  %s %s  peau de %.2f m" % (z[0], z[1], z[2], *z[3], *((z[5] - z[4]) * 1000), z[6], z[7], z[8]))
