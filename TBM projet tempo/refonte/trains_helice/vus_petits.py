# -*- coding: utf-8 -*-
"""cales et tablette seules : triangles qu'aucune vue tout autour ne montre (rien d'autre dans la scene : c'est donc un minimum de triangles caches)"""
import vus
from vus import *
def bilan(m, t, K, L=1000, H=800):
    S = net(charge([m], {m: t} if t else {})) if t else net(charge([m])); tri = np.concatenate([s["V"] for s in S]); no = np.concatenate([np.full(len(s["V"]), s["noeud"]) for s in S]); C = tri.mean(1); N = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); vu = np.zeros(len(tri), bool)
    for k in K(tri):
        k = np.asarray(k, float); o, a, r, ta = k[:3], k[3:6], k[6:9], k[9]; X = lance2(tri, k, L, H, 0); q = X[..., 0].astype(int); ok = q >= 0; b, c = X[..., 1][ok], X[..., 2][ok]; P = np.einsum("pk,pkc->pc", np.c_[1 - b - c, b, c], tri[q[ok]]); Z = np.full((H, L), np.inf); Z[ok] = np.linalg.norm(P - o, axis=1); u = np.cross(r, a); jj, ii = np.meshgrid(np.arange(L), np.arange(H)); D = P - o; zf = D @ a; sx = np.sign((D @ r / zf * (2 * (jj[ok] + .5) / L - 1)).sum()); sy = np.sign((D @ u / zf * (1 - 2 * (ii[ok] + .5) / H)).sum())
        d = C - o; z = d @ a; x = sx * (d @ r) / np.maximum(z, 1e-6) / (ta * L / H); y = sy * (d @ u) / np.maximum(z, 1e-6) / ta; g = np.nonzero((z > .03) & (np.abs(x) < .999) & (np.abs(y) < .999) & ((N * d).sum(1) < 0))[0]; e = np.linalg.norm(d[g], axis=1); vu[g[e <= Z[((1 - y[g]) / 2 * H).astype(int), ((x[g] + 1) / 2 * L).astype(int)] + .0005 + 1.6 * ta * z[g] / H]] = True; vu[np.unique(q[ok])] = True
    menage(); print("==", m, t, len(tri), "jamais vus", int((~vu).sum()))
    for n in np.unique(no): print("    %-24s %6d jamais vus %6d" % (n, (no == n).sum(), (~vu & (no == n)).sum()))
    return vu, no
def boule(tri, d, ta, hmin=-1.):
    c = (tri.reshape(-1, 3).min(0) + tri.reshape(-1, 3).max(0)) / 2; return [regarde(tuple(c + d * np.array((np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)))), tuple(c), ta) for e in (-1.2, -.5, 0., .5, 1.2) if np.sin(e) > hmin for a in np.arange(8) * np.pi / 4 + .1]
q = sys.argv[1]
if q == "tab": bilan("TABLETTE", dict(TAB_PORTE=5.33), lambda t: boule(t, .55, .42))
else: bilan("CALES_AVANT", None, lambda t: boule(t, .8, .45, 0.))
