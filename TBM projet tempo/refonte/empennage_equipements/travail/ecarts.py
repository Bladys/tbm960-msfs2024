"""py ecarts.py <e.npz> [seuil] : pour chaque piece, ecart entre la normale de coin et celle du triangle, et angle entre triangles voisins (aretes lisses) ; place du pire"""
import sys, numpy as np
z = np.load(sys.argv[1]); P, N, K = z["P"].astype(float), z["N"].astype(float), z["K"]; S = float(sys.argv[2]) if len(sys.argv) > 2 else 8; noms = [str(n) for n in z["noms"]]
g = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); A = np.linalg.norm(g, axis=1) / 2; g /= np.maximum(2 * A, 1e-12)[:, None]; d = np.degrees(np.arccos(np.clip((N * g[:, None]).sum(-1), -1, 1)))
print("%-28s %6s %8s %6s %6s %6s  %s" % ("piece", "tri", "aire", "med", "p95", "max", "aire a plus de %g deg (in2), ou" % S))
for k, n in enumerate(noms):
    if n.split("|")[1] != "Q": continue
    m = K == k; e = d[m].max(1); a = A[m]; o = np.argsort(e); c = np.cumsum(a[o]) / a.sum(); q = lambda f: e[o][min(len(o) - 1, np.searchsorted(c, f))]; w = np.where(e * np.sqrt(a) == (e * np.sqrt(a)).max())[0][0]
    print("%-28s %6d %8.1f %6.1f %6.1f %6.1f  %7.2f  %s" % (n.split("|")[0], m.sum(), a.sum(), q(.5), q(.95), e.max(), a[e > S].sum(), P[m][w].mean(0).round(2)))
