import sys; sys.path[:0] = [sys.argv[1]]
import numpy as np, cotes_aile as G
D = np.load(sys.argv[2]); O, n = G.plan_bout("saumon"); n = np.asarray(n, float) / np.linalg.norm(n); O = np.asarray(O, float); e = .032
X = np.cross(n, [0, 1.0, 0]); X /= np.linalg.norm(X); Y = np.cross(n, X); Y = Y if Y[1] > 0 else -Y; X = np.cross(Y, n); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = X, Y, n, O + e * n; I = np.linalg.inv(M)
T = np.concatenate([(np.c_[D[k + "|v"], np.ones(len(D[k + "|v"]))] @ I.T)[:, :3][D[k + "|t"]] for k in ("SAUMON_WINGLET", "SAUMON_BORD")])
def coupe(x, z):      # ordonnees locales Y ou la verticale (x, z) perce la peau
    a, b, c = (T[:, k][:, [0, 2]] for k in range(3)); d = (b - a)[:, 0] * (c - a)[:, 1] - (b - a)[:, 1] * (c - a)[:, 0]; p = np.array([x, z]); ok = abs(d) > 1e-12; d = np.where(ok, d, 1); s = ((p - a)[:, 0] * (c - a)[:, 1] - (p - a)[:, 1] * (c - a)[:, 0]) / d; t = ((b - a)[:, 0] * (p - a)[:, 1] - (b - a)[:, 1] * (p - a)[:, 0]) / d; m = ok & (s >= -1e-9) & (t >= -1e-9) & (s + t <= 1 + 1e-9); return sorted(set((T[:, 0, 1] + s * (T[:, 1, 1] - T[:, 0, 1]) + t * (T[:, 2, 1] - T[:, 0, 1]))[m].round(3)))
for x in (-17.0, -16.3, -15.6):
    for z in (.1, .3, 1.0, 2.0, 3.1): print("X %.1f z %.1f : peau a Y %s" % (x, z, coupe(x, z)))
