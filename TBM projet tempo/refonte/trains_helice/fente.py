"""bord de la porte de jambe : ecart entre le contour de la peau exterieure et celui du panneau interieur"""
from composantes import *
import numpy as np
from scipy.spatial import cKDTree
def bords(c):
    T = c["T"]; Y, inv = soude(c["V"][T].reshape(-1, 3), 2e-5); J = inv.reshape(-1, 3); ok = (J[:, 0] != J[:, 1]) & (J[:, 1] != J[:, 2]) & (J[:, 2] != J[:, 0]); J = J[ok]
    e = np.concatenate([J[:, [0, 1]], J[:, [1, 2]], J[:, [2, 0]]]); u, n = np.unique(np.sort(e, 1), axis=0, return_counts=True); L = u[n == 1]
    if not len(L): return None
    G = coo_matrix((np.ones(len(L)), (L[:, 0], L[:, 1])), shape=(len(Y),) * 2); nc, l = connected_components(G, directed=False); q = l[L[:, 0]]; best = max(np.unique(q), key=lambda k: np.linalg.norm(Y[L[q == k][:, 0]] - Y[L[q == k][:, 1]], axis=1).sum()); g = L[q == best]
    P = np.concatenate([Y[g[:, 0]] + (Y[g[:, 1]] - Y[g[:, 0]]) * t for t in np.linspace(0, 1, 12)]); return np.linalg.norm(Y[g[:, 0]] - Y[g[:, 1]], axis=1).sum(), P
for motif in ("PORTE_JAMBE_G", "COULISSE_G"):
    R = []
    for c in composantes("TRAIN_GAUCHE"):
        if motif not in c["noeud"]: continue
        b = bords(c)
        if b and b[0] > 1.2: R.append((b[0], len(c["T"]), c["mat"][7:], c["V"].mean(0).round(2).tolist(), b[1])); print(motif, "contour %.0f mm" % (1e3 * b[0]), len(c["T"]), "tri", c["mat"][7:], R[-1][3])
    for i in range(len(R)):
        for j in range(i + 1, len(R)):
            d = cKDTree(R[j][4]).query(R[i][4])[0] * 1e3; print("   ecart contour %d / %d : median %.1f mm, 10%% %.1f, 90%% %.1f, max %.1f" % (i, j, np.median(d), *np.percentile(d, (10, 90)), d.max()))
