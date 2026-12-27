# intersections exactes triangle contre triangle entre deux pieces d'un npz de sort_maillage.py, donnees dans le repere de la tige 1 ou 2 : <FD> <npz> <piece A> <piece B> <etat no> [tige]
import sys; sys.path[:0] = [sys.argv[1]]
import numpy as np, mouv_aile_gauchissement as K
D = np.load(sys.argv[2]); A, B, j = sys.argv[3], sys.argv[4], int(sys.argv[5]); i = int(sys.argv[6]) if len(sys.argv) > 6 else 0
W = D["TAB_BIELLETTE_%d|m" % (i + 1)][j] @ K._repere_tige(K.BOULONS[i], K.GUIDES[i], K.DIR_TAB)
def loc(n): v = D[n + "|v"]; return np.linalg.solve(W, D[n + "|m"][j] @ np.c_[v, np.ones(len(v))].T).T[:, :3][D[n + "|t"]]
P, Q = loc(A), loc(B); lo, hi = P.min(1), P.max(1); lq, hq = Q.min(1), Q.max(1); I, J = np.nonzero(((lo[:, None] < hq[None]) & (hi[:, None] > lq[None])).all(2))
def perce(S, T):      # aretes de S a travers le triangle T
    R = []
    for k in range(3):
        a, b = S[:, k], S[:, (k + 1) % 3]; u, v = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; n = np.cross(u, v); d = b - a; den = (n * d).sum(1); den = np.where(abs(den) < 1e-12, 1e-12, den); t = (n * (T[:, 0] - a)).sum(1) / den; p = a + t[:, None] * d; w = p - T[:, 0]; uu, uv, vv, wu, wv = (u * u).sum(1), (u * v).sum(1), (v * v).sum(1), (w * u).sum(1), (w * v).sum(1); dd = uv * uv - uu * vv; dd = np.where(abs(dd) < 1e-15, 1e-15, dd); s = (uv * wv - vv * wu) / dd; r = (uv * wu - uu * wv) / dd; ok = (t >= 0) & (t <= 1) & (s >= 0) & (r >= 0) & (s + r <= 1); R.append(p[ok])
    return np.concatenate(R)
X = np.concatenate([perce(P[I], Q[J]), perce(Q[J], P[I])]) if len(I) else np.zeros((0, 3)); print(A, B, D["etats"][j], len(X), "points d'intersection ; x %s y %s z %s" % tuple((X[:, k].min().round(3), X[:, k].max().round(3)) for k in range(3)) if len(X) else "aucune")
if len(X): print(np.unique(X.round(2), axis=0)[:14].tolist())
