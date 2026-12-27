# -*- coding: utf-8 -*-
"""Apercu immediat de la forme haute de l'essai a sec : echantillons par face, tampon de profondeur. voir_haut.py vue..."""
import sys; from voir_sec import *
FC = dict(COL); 
def quads(n, F):
    if isinstance(F, np.ndarray): return F
    q = []
    for f in F:
        if len(f) == 4: q.append(f)
        elif len(f) == 3: q.append((*f, f[2]))
        else: q += [(f[0], f[i], f[i + 1], f[i + 1]) for i in range(1, len(f) - 1)]
    return np.array(q)
def rendh(oeil, vise, champ, W=1000, H=700, garde=None, sauf=()):
    o = np.asarray(oeil, float); d = np.asarray(vise, float) - o; d /= np.linalg.norm(d); r = np.cross(d, [0, 1., 0]); r /= np.linalg.norm(r); u = np.cross(r, d); f = W / 2 / math.tan(math.radians(champ / 2)); PX_, D_, C_ = [], [], []; L1 = np.array([.45, .75, -.5]); L1 /= np.linalg.norm(L1); L2 = np.array([-.7, .35, -.6]); L2 /= np.linalg.norm(L2)
    for (q, n), (v, F, M, m) in T.items():
        if q != "HAUT" or n.startswith("outil") or any(s in n for s in sauf) or (garde and not any(n.startswith(g) for g in garde)): continue
        P = v @ M[:3, :3].T + M[:3, 3]; Q = quads(n, F); nf = np.cross(P[Q[:, 2]] - P[Q[:, 0]], P[Q[:, 3]] - P[Q[:, 1]]); tri = Q[:, 2] == Q[:, 3]; nf[tri] = np.cross(P[Q[tri, 1]] - P[Q[tri, 0]], P[Q[tri, 2]] - P[Q[tri, 0]]); lisse = isinstance(F, np.ndarray)
        if m is None: cc = np.tile((.40, .39, .39) if "CUIR" in n else (.2, .2, .2) if "FILS" in n else (.5, .52, .53) if "PAL" in n else (.5, .51, .55), (len(Q), 1))
        else:
            cc = []
            for g, k in zip(F, m): cc += [COL.get(k, (.6, .3, .6))] * (1 if len(g) <= 4 else len(g) - 2)
            cc = np.array(cc)
        if lisse:
            N = np.zeros_like(P)
            for j in range(4): np.add.at(N, Q[:, j], nf)
            N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
        nf = nf / np.maximum(np.linalg.norm(nf, axis=1), 1e-12)[:, None]; X = P - o; z = X @ d; x = W / 2 + f * (X @ r) / z; y = H / 2 - f * (X @ u) / z; qx, qy, qz = x[Q], y[Q], z[Q]; ok = (qz > .3).all(1) & (qx.max(1) > 0) & (qx.min(1) < W) & (qy.max(1) > 0) & (qy.min(1) < H); taille = np.maximum(np.ptp(qx, axis=1), np.ptp(qy, axis=1)); K = np.clip(np.ceil(taille * 1.25), 1, 60).astype(int)
        for k in np.unique(K[ok]):
            i = np.nonzero(ok & (K == k))[0]; t = (np.arange(k) + .5) / k; a, b = [w.ravel() for w in np.meshgrid(t, t)]; w = np.stack([(1 - a) * (1 - b), a * (1 - b), a * b, (1 - a) * b]); pr = 1 / qz[i]; iz = pr @ w; sx, sy = (qx[i] @ w), (qy[i] @ w); zz = 1 / iz
            if lisse: nn = np.einsum("fjc,js->fsc", N[Q[i]], w); nn /= np.maximum(np.linalg.norm(nn, axis=-1, keepdims=True), 1e-9)
            else: nn = np.repeat(nf[i][:, None], k * k, 1)
            dos = np.repeat((nf[i] @ d > 0)[:, None], k * k, 1); vv = -d; h1, h2 = L1 + vv, L2 + vv; h1, h2 = h1 / np.linalg.norm(h1), h2 / np.linalg.norm(h2); s = .16 + .5 * np.clip(nn @ L1, 0, 1) + .22 * np.clip(nn @ L2, 0, 1); sp = .45 * np.clip(nn @ h1, 0, 1) ** 45 + .2 * np.clip(nn @ h2, 0, 1) ** 45; c = cc[i][:, None] * s[..., None] + sp[..., None]; c = np.where(dos[..., None], np.array([1, .05, .05]) * .7, c); g = (sx >= 0) & (sx < W) & (sy >= 0) & (sy < H); PX_.append((sy[g].astype(int) * W + sx[g].astype(int)).astype(np.int32)); D_.append(zz[g].astype(np.float32)); C_.append(c[g].astype(np.float32))
    p, z, c = np.concatenate(PX_), np.concatenate(D_), np.concatenate(C_); i = np.argsort(-z, kind="stable"); I = np.full((H * W, 3), .05, np.float32); I[p[i]] = c[i]; return Image.fromarray((np.clip(I.reshape(H, W, 3), 0, 1) ** .7 * 255).astype(np.uint8))
if __name__ == "__main__":
    L = [rendh(*VUES[v], W=900, H=600) for v in sys.argv[2:]]; W = Image.new("RGB", (900 * min(2, len(L)), 600 * ((len(L) + 1) // 2)))
    for i, im in enumerate(L): W.paste(im, (900 * (i % 2), 600 * (i // 2)))
    W.save(V + "crops/sech.png"); print(W.size)
