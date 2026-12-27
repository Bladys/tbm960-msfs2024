"""python recouvre.py <uv.npz> <cote> : pixels de la planche pris par deux ilots differents"""
import numpy as np, sys
Z = np.load(sys.argv[1]); S = int(sys.argv[2]); P, U, K, no, mi = (Z[k] for k in ("P", "U", "K", "noms", "mi")); q = np.round(U.reshape(-1, 2) * 1e6).astype(np.int64); cle = np.array([hash(mi[k]) % 10**9 if mi[k] else int(k) for k in K]); _, v = np.unique(np.c_[np.repeat(cle, 3), q], axis=0, return_inverse=True); v = v.reshape(-1, 3)
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
n = v.max() + 1; _, g = connected_components(coo_matrix((np.ones(2 * len(v)), (np.r_[v[:, 0], v[:, 1]], np.r_[v[:, 1], v[:, 2]])), (n, n))); il = g[v[:, 0]]
C = np.full((S, S), -1, np.int64); T = np.full((S, S), -1, np.int64); deux = {}
for i in range(len(U)):
    a = U[i] * S - .5; x0, y0 = np.floor(a.min(0)).astype(int); x1, y1 = np.ceil(a.max(0)).astype(int); x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, S - 1), min(y1, S - 1)
    d = (a[1, 0] - a[0, 0]) * (a[2, 1] - a[0, 1]) - (a[2, 0] - a[0, 0]) * (a[1, 1] - a[0, 1])
    if abs(d) < 1e-9 or x1 < x0 or y1 < y0: continue
    X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); s = ((X - a[0, 0]) * (a[2, 1] - a[0, 1]) - (a[2, 0] - a[0, 0]) * (Y - a[0, 1])) / d; t = ((a[1, 0] - a[0, 0]) * (Y - a[0, 1]) - (X - a[0, 0]) * (a[1, 1] - a[0, 1])) / d; m = (s >= 0) & (t >= 0) & (s + t <= 1); y, x = Y[m], X[m]; c = C[y, x]; b = (c >= 0) & (c != il[i])
    for h in np.unique(c[b]): k = (str(no[K[i]]), str(no[K[T[y, x][c == h][0]]])); deux[k] = deux.get(k, 0) + int((c == h).sum())
    C[y, x] = il[i]; T[y, x] = i
print("occupes %.1f %%" % (100 * (C >= 0).mean()), "ilots", len(np.unique(il)), "hors planche", int(((U < 0) | (U > 1)).any((1, 2)).sum()), "pixels a deux ilots", sum(deux.values())); [print("  ", k, v) for k, v in sorted(deux.items(), key=lambda z: -z[1])[:25]]
if len(sys.argv) > 3:
    for s in sys.argv[3:]:
        c = np.array([float(x) for x in s.split(",")]); i = int(np.argmin(np.linalg.norm(P.mean(1) - c, axis=1))); print(no[K[i]], np.round(P[i], 2).tolist(), "uv px", np.round(U[i] * S, 1).tolist())
