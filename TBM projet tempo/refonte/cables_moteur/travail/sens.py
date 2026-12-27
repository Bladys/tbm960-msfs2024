"""sens.py [src=avion] : les coques dont le sens est garde (garde_sens) tournent-elles bien leur face vers le dehors ? (normale moyenne contre le centre de la coque)"""
import atelier as AT, numpy as np, geo
from scipy.sparse.csgraph import connected_components; from scipy.sparse import coo_matrix
geo.SENS_SUIT = True; D, E = AT.tout(AT.MIENNES); tot = mal = 0
for n, p in D.items():
    g = geo.faces_gardees(p)
    if g is None or n in ("POUTRE_CENTRALE", "GAINES_ANTIFEU", "GAINES_ANNELEES"): continue
    T, k = AT.triangles(p); N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); C = T.mean(1); g = np.array(g)[k]
    u, i = np.unique(np.round(T.reshape(-1, 3), 4), axis=0, return_inverse=True); i = i.reshape(-1, 3); a = np.r_[i[:, 0], i[:, 1]]; b = np.r_[i[:, 1], i[:, 2]]; c, l = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(len(u), len(u))), False); s = l[i[:, 0]]; bad = []
    for q in np.unique(s[g]):
        K = s == q; w = np.linalg.norm(N[K], axis=1); m = (C[K] * w[:, None]).sum(0) / w.sum(); v = ((C[K] - m) * N[K]).sum()
        if v < 0: bad.append((K.sum(), AT.st(m), sorted({p.m[x] for x in k[K]})))
    tot += len(np.unique(s[g])); mal += len(bad); print("%-22s gardees %3d, vers le dedans %d %s" % (n, len(np.unique(s[g])), len(bad), bad[:4]))
print("total", tot, "coques gardees,", mal, "vers le dedans")
