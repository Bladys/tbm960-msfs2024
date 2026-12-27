# -*- coding: utf-8 -*-
"""Chocs entre les sieges construits et la cabine (sans ses anciens sieges), portes et escalier fermes.   python chocs.py <releve.npz> <cabine.npz : V, F, N nom de chaque face>
Triangle contre triangle : les aretes de l'un percent-elles l'autre ? Longueur percee la plus grande, par couple de pieces."""
import sys, json, numpy as np
from scipy.spatial import cKDTree
DEC = np.array([float(x) for x in sys.argv[3].split(",")]) if len(sys.argv) > 3 else np.zeros(3)      # essai de la methode : sieges decales expres
A, B = np.load(sys.argv[1]), np.load(sys.argv[2], allow_pickle=True); I = json.loads(str(A["index"])); T2 = B["V"][B["F"]].astype(float); print({k: B[k].shape for k in B.files}); W = B["W"] if "W" in B.files else None; N2 = B["N"] if "N" in B.files else None; c2 = T2.mean(1); r2 = np.linalg.norm(T2 - c2[:, None], axis=2).max(1)
nom2 = (lambda i: str(N2[W[i]]) if W is not None and len(W) == len(T2) else str(N2[i])) if N2 is not None else (lambda i: "cabine")


def perce(S, T):
    """segments S (n, 3 aretes, 2, 3) contre triangles T (n, 3, 3) : longueur du bout de segment le plus court passe de l'autre cote, 0 sinon."""
    a, b, c = T[:, None, 0], T[:, None, 1], T[:, None, 2]; o, d = S[:, :, 0], S[:, :, 1] - S[:, :, 0]; e1, e2 = b - a, c - a; p = np.cross(d, e2); de = (e1 * p).sum(-1); ok = np.abs(de) > 1e-12; iv = np.where(ok, 1 / np.where(ok, de, 1), 0); s = o - a; u = (s * p).sum(-1) * iv; q = np.cross(s, e1); v = (d * q).sum(-1) * iv; t = (e2 * q).sum(-1) * iv; m = ok & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t < 1); n = np.cross(e1, e2); n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12); h = np.abs((d * n).sum(-1)); return np.where(m, np.minimum(t, 1 - t) * h, 0).max(1), np.where(m[..., None], o + d * t[..., None], 0).sum(1) / np.maximum(m.sum(1), 1)[:, None]


gros = r2 > 6
for k, o in enumerate(I):
    if o["nom"] in ("CABINE_SURPIQURES_PASSAGERS",): continue
    T = A["o%dV" % k][A["o%dT" % k]].astype(float) + DEC; c = T.mean(1); r = np.linalg.norm(T - c[:, None], axis=2).max(1); P = []
    t = cKDTree(c); lim = float(r.max())
    for g, z in ((np.flatnonzero(~gros), None), (np.flatnonzero(gros), None)):
        q = t.query_ball_point(c2[g], r2[g] + lim)
        for j, l in zip(g, q):
            if l: l = np.array(l); l = l[np.linalg.norm(c[l] - c2[j], axis=1) < r[l] + r2[j]]; P.append(np.stack([l, np.full(len(l), j)], 1))
    if not P: continue
    P = np.concatenate(P); R = {}
    for z in np.array_split(P, len(P) // 200000 + 1):
        X, Y = T[z[:, 0]], T2[z[:, 1]]; S = lambda K: np.stack([K, np.roll(K, -1, 1)], 2); h1, p1 = perce(S(X), Y); h2, p2 = perce(S(Y), X); h = np.maximum(h1, h2)
        for i in np.flatnonzero(h > .01): n = nom2(z[i, 1]); a = R.setdefault(n, [0, 0, None]); a[0] += 1; a[1], a[2] = (h[i], (p1 if h1[i] > h2[i] else p2)[i]) if h[i] > a[1] else (a[1], a[2])
    for n, (m, h, p) in sorted(R.items(), key=lambda x: -x[1][1]): print("%-34s %-40s %5d triangles, au moins %.2f po, vers (%.1f, %.1f, %.1f)" % (o["nom"], n, m, h, *p))
