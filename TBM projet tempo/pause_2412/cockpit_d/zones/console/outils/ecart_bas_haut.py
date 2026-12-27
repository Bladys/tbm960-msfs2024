# -*- coding: utf-8 -*-
"""ecart_bas_haut.py [noeud...] : distance de chaque sommet de la forme haute a la surface de la forme basse (mm), par finition. Dit ou la forme basse est trop anguleuse."""
import sys, json, numpy as np
from scipy.spatial import cKDTree
A, B = (np.load("../brouillon/pieces_%d.npz" % i) for i in (0, 1)); JA, JB = ({x[0]: x for x in json.loads(bytes(Z["__j"]).decode())} for Z in (A, B))
def tri(Z, k):
    v = Z[k + "|v"]; n = Z[k + "|n"]; f = Z[k + "|f"]; m = Z[k + "|m"]; o = np.r_[0, np.cumsum(n)]; T = []; M = []
    for i in range(len(n)):
        q = f[o[i]:o[i + 1]]
        for j in range(1, len(q) - 1): T.append((q[0], q[j], q[j + 1])); M.append(m[i])
    return v, np.array(T), np.array(M)
def proj(p, a, b, c):
    """distance de p (n,3) aux triangles (n,k,3)"""
    ab, ac, ap = b - a, c - a, p[:, None] - a; d1, d2 = (ab * ap).sum(-1), (ac * ap).sum(-1); bb, cc, bc = (ab * ab).sum(-1), (ac * ac).sum(-1), (ab * ac).sum(-1); D = np.maximum(bb * cc - bc * bc, 1e-12)
    v = (cc * d1 - bc * d2) / D; w = (bb * d2 - bc * d1) / D; ok = (v >= 0) & (w >= 0) & (v + w <= 1); q = a + ab * v[..., None] + ac * w[..., None]; r = np.where(ok, np.linalg.norm(p[:, None] - q, axis=-1), 1e9)
    for s, t in ((a, b), (a, c), (b, c)):
        u = t - s; h = np.clip(((p[:, None] - s) * u).sum(-1) / np.maximum((u * u).sum(-1), 1e-12), 0, 1); r = np.minimum(r, np.linalg.norm(p[:, None] - s - u * h[..., None], axis=-1))
    return r.min(1)
rng = np.random.default_rng(1)
for k in sys.argv[1:] or [k for k in JB if k in JA]:
    v, T, M = tri(A, k); V, TT, MM_ = tri(B, k); fins = JB[k][2]
    if JA[k][1] != JB[k][1]: print(k, "porteur different")
    P3 = v[T]; a = np.linalg.norm(np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0]), axis=1) / 2; n = np.maximum(3, (a * 2.5).astype(int)); n = np.minimum(n, 4000); idx = np.repeat(np.arange(len(T)), n); r = rng.random((len(idx), 2)); f = r.sum(1) > 1; r[f] = 1 - r[f]; S = P3[idx, 0] + (P3[idx, 1] - P3[idx, 0]) * r[:, :1] + (P3[idx, 2] - P3[idx, 0]) * r[:, 1:]
    K = cKDTree(S); fv = np.full(len(V), -1); fv[TT.ravel()] = np.repeat(MM_, 3); sel = np.nonzero(fv >= 0)[0]; sel = sel if len(sel) < 40000 else rng.choice(sel, 40000, replace=False); R = np.zeros(len(sel))
    for i in range(0, len(sel), 4000):
        s = sel[i:i + 4000]; _, j = K.query(V[s], k=8); t = idx[j]; R[i:i + 4000] = proj(V[s], P3[t][:, :, 0], P3[t][:, :, 1], P3[t][:, :, 2])
    for m in sorted(set(fv[sel].tolist())):
        q = R[fv[sel] == m]
        if np.percentile(q, 99) > .12: w = sel[fv[sel] == m][np.argsort(-q)[:3]]; print("%-16s %-18s mediane %.2f  90 %% %.2f  99 %% %.2f  max %.2f   pires %s" % (k, fins[m], np.median(q), np.percentile(q, 90), np.percentile(q, 99), q.max(), V[w].round(1).tolist()))
