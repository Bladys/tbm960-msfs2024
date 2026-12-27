# -*- coding: utf-8 -*-
"""Dernier ajustement de la forme basse : chaque sommet glisse sur sa normale pour que les facettes passent au milieu de la surface haute (moindres carres). Lit et ecrit travail/grille_bas.npz."""
import numpy as np, os, sys
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix, identity
from scipy.sparse.linalg import spsolve
V_ = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/volants/"; f = V_ + "travail/grille_bas.npz"
def indices(A, pil, nez):
    """la meme soudure que construit.peau : sommets uniques, quadrangles"""
    m, n = A.shape[0], A.shape[1] - 1; mp, h = pil.shape[0], pil.shape[1] - 1; V = [A[:, :n].reshape(-1, 3)]; k = m * n; ia = np.arange(k).reshape(m, n); ip = np.zeros((mp, h + 1), int); ip[0] = ia[-1, np.arange(h + 1) % n]; ip[1:] = k + np.arange((mp - 1) * (h + 1)).reshape(mp - 1, h + 1); V.append(pil[1:].reshape(-1, 3)); k += (mp - 1) * (h + 1); iz = np.zeros((mp, h + 1), int); iz[1:-1, 1:-1] = k + np.arange((mp - 2) * (h - 1)).reshape(mp - 2, h - 1); iz[0] = ia[-1, (n - np.arange(h + 1)) % n]; iz[:, 0], iz[:, -1], iz[-1] = ip[:, 0], ip[:, -1], ip[-1]; iz[0, 0], iz[0, -1] = ip[0, 0], ip[0, -1]; V.append(nez[1:-1, 1:-1].reshape(-1, 3)); V = np.vstack(V); F = []
    for i in range(m - 1):
        for q in range(n): F.append((ia[i, q], ia[i, (q + 1) % n], ia[i + 1, (q + 1) % n], ia[i + 1, q]))
    for J, inv in ((ip, 0), (iz, 1)):
        for i in range(mp - 1):
            for q in range(h): t = (J[i, q], J[i, q + 1], J[i + 1, q + 1], J[i + 1, q]); F.append(t[::-1] if inv else t)
    return V, np.array(F), ia, ip, iz
def tri(F): return np.vstack([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
def norm(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def hautes():
    z = np.load(V_ + "travail/haute.npz"); P, N = [], []
    for k, b in (("cuir0", 1), ("bague", 1), ("pil", 0), ("nez", 0), ("corps", 1)):
        G = z[k].astype(float); H = np.concatenate([G, G[:, :1]], 1) if b else G; n = norm(np.cross(np.gradient(H, axis=1), np.gradient(H, axis=0))); c = H.mean(1, keepdims=True) if b else np.array([104., 98, 28]); n = n * np.sign(((H - c) * n).sum(-1).mean()); P.append(H.reshape(-1, 3)); N.append(n.reshape(-1, 3))
    return np.vstack(P), np.vstack(N)
def proche(P, V, T, kv=10):
    """pied de chaque point sur la forme basse : triangle, coordonnees barycentriques, ecart signe"""
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; nt = norm(np.cross(B - A, C - A)); ct = cKDTree((A + B + C) / 3); _, I = ct.query(P, kv); best = np.full(len(P), 1e9); K = np.zeros(len(P), int); W = np.zeros((len(P), 3))
    for j in range(kv):
        t = I[:, j]; a, b, c = A[t], B[t], C[t]; u, v, w = b - a, c - a, P - a; uu, uv, vv, wu, wv = (np.einsum("ij,ij->i", *q) for q in ((u, u), (u, v), (v, v), (w, u), (w, v))); D = uu * vv - uv * uv; s = (vv * wu - uv * wv) / np.maximum(D, 1e-12); r = (uu * wv - uv * wu) / np.maximum(D, 1e-12); s, r = np.clip(s, 0, 1), np.clip(r, 0, 1); q = np.maximum(s + r, 1); s, r = s / q, r / q; x = a + s[:, None] * u + r[:, None] * v; d = np.linalg.norm(P - x, axis=1); m = d < best; best[m] = d[m]; K[m] = t[m]; W[m] = np.stack([1 - s - r, s, r], 1)[m]
    x = np.einsum("ij,ijk->ik", W, V[T[K]]); return K, W, np.einsum("ij,ij->i", P - x, nt[K]), nt[K], best
if __name__ == "__main__":
    g = dict(np.load(f)); A, pil, nez = (g[k].astype(float) for k in ("A", "pil", "nez")); V, F, ia, ip, iz = indices(A, pil, nez); T = tri(F); c = V.mean(0); P, N = hautes(); r = np.random.default_rng(5); q = r.permutation(len(P))[:90000]; P, N = P[q], N[q]; n0 = ia.shape[1]
    def etat(V, dit):
        K, W, d, nt, b = proche(P, V, T); ok = (np.abs(np.einsum("ij,ij->i", nt, N)) > .5) & (b < 1.6) & (np.abs(np.abs(d) - b) < .35); s = np.sign(np.einsum("ij,ij->i", nt, N)[ok].mean()); d = d * s; print("%s : moyenne %+.3f, rms %.3f, 95 %% %.2f, 99 %% %.2f, max %.2f mm (%d points)" % (dit, d[ok].mean(), d[ok].std(), *np.percentile(np.abs(d[ok]), (95, 99)), np.abs(d[ok]).max(), ok.sum())); return K, W, d, ok, s
    K, W, d, ok, s = etat(V, "avant"); V0 = V.copy(); E = np.unique(np.sort(np.vstack([F[:, [k, (k + 1) % 4]] for k in range(4)]), 1), axis=0); nv = len(V); Gr = coo_matrix((np.r_[np.ones(len(E)), -np.ones(len(E))], (np.r_[np.arange(len(E)), np.arange(len(E))], np.r_[E[:, 0], E[:, 1]])), shape=(len(E), nv)).tocsr(); tot = np.zeros(nv)
    for tour in range(3):
        tn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * s; vn = np.zeros_like(V); [np.add.at(vn, T[:, k], tn) for k in range(3)]; vn[:n0, 0] = 0; vn = norm(vn); nv = len(V); i = np.repeat(np.arange(ok.sum()), 3); w = (W[ok] * np.einsum("ijk,ik->ij", vn[T[K[ok]]], norm(tn)[K[ok]])).ravel(); M = coo_matrix((w, (i, T[K[ok]].ravel())), shape=(ok.sum(), nv)).tocsr(); H = (M.T @ M + 6. * identity(nv) + 5. * (Gr.T @ Gr)).tocsc(); o = spsolve(H, M.T @ np.clip(d[ok], -.6, .6) - 5. * (Gr.T @ (Gr @ tot))); o = np.clip(tot + o, -.5, .5) - tot; tot += o; V = V + vn * o[:, None]; K, W, d, ok, s = etat(V, "tour %d" % tour)
    print("deplacement le plus grand %.2f mm" % np.linalg.norm(V - V0, axis=1).max()); A2 = V[ia]; g["A"] = np.concatenate([A2, A2[:, :1]], 1).astype(np.float32); g["pil"], g["nez"] = V[ip].astype(np.float32), V[iz].astype(np.float32); np.savez_compressed(f + ".neuf.npz", **g); os.replace(f + ".neuf.npz", f)
