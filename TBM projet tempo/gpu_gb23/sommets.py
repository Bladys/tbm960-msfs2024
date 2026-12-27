# sommets uniques (mm, repere du chariot : x gauche, y haut, a avant) des grandes toleries du modele fourni
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/gpu_gb23")
from mesure import *
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
j, acc, B = lis(D + "Guinault_LOD0.glb"); p = j["meshes"][0]["primitives"][0]; X = acc(p["attributes"]["POSITION"]).astype(float); X = np.c_[-X[:, 2], X[:, 1], X[:, 0]] * 1000; I = acc(p["indices"]).reshape(-1, 3).astype(int)
_, inv = np.unique(np.round(X, 2), axis=0, return_inverse=True); W = inv.ravel()[I]; e = np.vstack([W[:, :2], W[:, 1:]]); n, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(W.max() + 1,) * 2), directed=False); g = l[W[:, 0]]
R = []
for k in np.unique(g):
    t = I[g == k]; V = X[t].reshape(-1, 3); a, b = V.min(0), V.max(0); R.append((float(np.prod(b - a + 1)), len(t), V))
R.sort(key=lambda r: -r[0])
for k in [int(v) for v in sys.argv[1:]]:
    v, n, V = R[k]; U = np.unique(np.round(V, 0), axis=0); print("== piece", k, n, "t", len(U), "sommets")
    N = np.cross(V[1::3] - V[0::3], V[2::3] - V[0::3]); ar = np.linalg.norm(N, axis=1) / 2; N = N / (2 * ar[:, None] + 1e-9); F = {}
    for i, (q, s) in enumerate(zip(np.round(N, 1) + 0., ar)): F.setdefault(tuple(q), []).append(i)
    for q, L in sorted(F.items(), key=lambda e: -sum(ar[e[1]]))[:9]:
        P = np.unique(np.round(np.concatenate([V[3 * i:3 * i + 3] for i in L]), 0), axis=0); print("  normale", q, "aire %.0f cm2" % (sum(ar[L]) / 100), " | ".join("%d,%d,%d" % tuple(r) for r in P[:12]))
