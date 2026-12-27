# angles entre faces voisines du pommeau (forme basse) : ce qui se voit en silhouette
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/console/outils")
import numpy as np, collections, time, mobiles as MO
from forme import raz
def angles(p, fin="plastique_pommeau"):
    V = np.round(p.v, 4); _, inv = np.unique(V, axis=0, return_inverse=True); inv = inv.ravel(); E = collections.defaultdict(list)
    for f, m in zip(p.f, p.m):
        if m != fin: continue
        g = [inv[i] for i in f]; a, b, c = p.v[f[0]], p.v[f[1]], p.v[f[-1]]; n = np.cross(b - a, p.v[f[2]] - a) + (np.cross(p.v[f[2]] - a, p.v[f[3]] - a) if len(f) == 4 else 0); l = np.linalg.norm(n)
        if l < 1e-9: continue
        for i in range(len(g)): E[tuple(sorted((g[i], g[(i + 1) % len(g)])))].append((n / l, p.v[f[i]], p.v[f[(i + 1) % len(f)]]))
    A, P = [], []
    for k, L in E.items():
        if len(L) == 2 and k[0] != k[1]: A.append(np.degrees(np.arccos(np.clip(L[0][0] @ L[1][0], -1, 1)))); P.append((L[0][1] + L[0][2]) / 2)
    return np.array(A), np.array(P)
if __name__ == "__main__":
    raz(); t = time.time(); p = MO.pommeau(0)[0]; A, P = angles(p); n = sum(len(f) - 2 for f, m in zip(p.f, p.m) if m == "plastique_pommeau"); print("pommeau", n, "triangles ; angles entre faces : mediane %.1f, 90 %% %.1f, 99 %% %.1f, max %.1f deg ; %.1f s" % (np.median(A), np.percentile(A, 90), np.percentile(A, 99), A.max(), time.time() - t))
    k = np.argsort(-A)[:14]; [print("  %.1f deg en" % A[i], P[i].round(1).tolist()) for i in k]
