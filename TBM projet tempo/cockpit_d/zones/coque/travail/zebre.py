# -*- coding: utf-8 -*-
"""zebre.py [nom] [fichier.npz] : montant pilote vu des deux yeux, sans Blender : lumiere douce, lumiere rasante, reflets zebres. Sans fichier : surfaces calculees a l'instant (porte.py), avec les normales exactes."""
import sys, json, numpy as np; sys.dont_write_bytecode = True
sys.path.insert(0, "../../../socle"); import lu; from PIL import Image
YEUX = dict(photo=(12.76, 21.94, -142.34), oeil=(11.4, 25.2, -135.0)); CAD = dict(photo=(np.array([.40, .06, .915]), 17), oeil=(np.array([.60, -.12, .79]), 27), haut=(np.array([.38, .22, .90]), 26)); YEUX['haut'] = (6.0, 22.0, -145.0)
u_ = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-15)
def nq(V, Q): T = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]); return T[np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1) > 1e-10]
def grille(f, U, V):
    X = f(U, V); n, m = X.shape[:2]; du, dv = np.gradient(X, axis=0), np.gradient(X, axis=1); N = u_(np.cross(du, dv)); i = np.arange(n * m).reshape(n, m); Q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); T = nq(X.reshape(-1, 3), Q); s = np.sign(((np.array([0, 20, -132.]) - X) * N).sum(2)).sum(); s = 1 if s >= 0 else -1; return X.reshape(-1, 3), (N * s).reshape(-1, 3), T if s > 0 else T[:, ::-1]
def scene():
    """liste (V, N ou None, T, couleur)"""
    z = np.load("porte_coin.npz"); L = []; C = {"PP_GACHES": (.62, .50, .2), "PP_CADRE_JOINT": (.05,) * 3, "PP_JOINT_TUBE": (.05,) * 3, "PP_CADRE": (.08,) * 3, "PP_VOYANTS": (.15, .5, .25)}
    for k in z.files:
        if k.endswith("|v") and not k.startswith(("PP_PEAU", "VITRE")): L.append((z[k], None, z[k[:-1] + "t"], C.get(k[:-2], (.80, .78, .73))))
    return L
def coque_f():
    import haut, porte, conges, casquette, bas; haut.tout(); bas.tout(); porte.tout(); casquette.tout(); import noyau; L = []; E, P = conges.nap("COQ_PAROI_G", "entourage_porte"), conges.nap("COQ_PLAFOND", "pb_M")
    L.append((*grille(E.f, np.linspace(0, 2, 700), np.r_[np.linspace(0, 2, 9)[:-1], np.linspace(2, 7, 90)]), (.86, .84, .78))); L.append((*grille(P.f, np.linspace(0, 2, 700), np.linspace(1, 7, 160)), (.86, .84, .78)))
    for n in noyau.NAPPES:
        if n is E or n is P or getattr(n, "haut_seul", False) or n.noeud not in ("COQ_PAROI_G", "COQ_PLAFOND", "COQ_CASQUETTE", "COQ_CAPOT_MONTANT"): continue
        v, q = n.maille(False)[:2]; L.append((np.asarray(v), None, nq(np.asarray(v), np.asarray(q)), (.10, .10, .11) if "CASQ" in n.noeud else ((.05,) * 3 if "joint" in n.ile else (.86, .84, .78))))
    return L
def rend(L, oeil, dirv, demi, w=620, h=760):
    f = u_(np.asarray(dirv, float)); r = u_(np.cross([0, 1, 0], f)) ; r = -r if r @ [1, 0, 0] > 0 else r; up = np.cross(f, r); up = up if up[1] > 0 else -up; M = np.stack([r, up, f]); k = np.tan(np.radians(demi)); P = lu.Poste(); V, T, G, j = [], [], [], 0; NN = []
    for i, (v, n, t, c) in enumerate(L):
        V.append(v); T.append(t + j); G.append(np.full(len(t), i)); j += len(v)
        if n is None: n = np.zeros_like(v)
        NN.append(n)
    V, T, G, NN = np.concatenate(V), np.concatenate(T), np.concatenate(G), np.concatenate(NN); o = np.asarray(oeil, float); A = (V[T] - o) @ M.T; A[:, :, :2] *= [1 / k, 1 / k * w / h]; g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); ok = (A[:, :, 2] > .3).all(1); lis_ = NN[T[:, 0]].any(1); face = ((V[T[:, 0]] - o) * g).sum(1) < 0; ok &= face | ~lis_; I = np.flatnonzero(ok); A = A[I]; z = A[:, :, 2]
    import numpy as _n; X, Y = (A[:, :, 0] / z + 1) * w / 2, (1 - A[:, :, 1] / z) * h / 2; v = (X.max(1) > 0) & (X.min(1) < w) & (Y.max(1) > 0) & (Y.min(1) < h); I, X, Y, z = I[v], X[v], Y[v], z[v]; n = max(w, h); p, ww, t = lu.trame(X, Y, 1 / z, n); s = np.lexsort((-ww, p)); p, t, ww = p[s], t[s], ww[s]; q = np.r_[True, p[1:] != p[:-1]]; p, t, ww = p[q], I[t[q]], ww[q]; y, x = np.divmod(p, n); q = (x < w) & (y < h); x, y, t, ww = x[q], y[q], t[q], ww[q]
    d = np.stack([((x + .5) * 2 / w - 1) * k, (1 - (y + .5) * 2 / h) * k * h / w, np.ones(len(x))], 1) @ M; Pp = o + d / ww[:, None]; a, b, c = V[T[t, 0]], V[T[t, 1]], V[T[t, 2]]; e1, e2, e0 = b - a, c - a, Pp - a; d11, d12, d22 = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1); d1, d2 = (e0 * e1).sum(1), (e0 * e2).sum(1); de = d11 * d22 - d12 ** 2 + 1e-18; bv, bw = (d22 * d1 - d12 * d2) / de, (d11 * d2 - d12 * d1) / de; bv, bw = np.clip(bv, 0, 1)[:, None], np.clip(bw, 0, 1)[:, None]
    N = NN[T[t, 0]] * (1 - bv - bw) + NN[T[t, 1]] * bv + NN[T[t, 2]] * bw; pl = ~N.any(1); N[pl] = np.cross(e1, e2)[pl]; N = u_(N); dv = u_(d); N = np.where(((N * dv).sum(1) > 0)[:, None], -N, N); C = np.array([l[3] for l in L])[G[t]]; R = dv - 2 * (dv * N).sum(1)[:, None] * N; o_ = []
    soleil, ras = u_(np.array([-.75, .45, -.2])), None; l1 = np.clip((N * soleil).sum(1), 0, 1); base = C * (.42 + .22 * N[:, 1:2] + .55 * l1[:, None])
    lr = u_(np.array([-.35, .93, .12])); l2 = np.clip((N * lr).sum(1) + .25, 0, 1); rasante = C * (.05 + 1.1 * l2[:, None]); ze = .5 + .5 * np.tanh(5 * np.sin(R @ u_(np.array([.2, 1, .35])) * 26)); zeb = np.where(pl[:, None], C * .4, np.stack([ze] * 3, 1))
    for c in (base, rasante, zeb): m = np.ones((h, w, 3)) * (.62, .74, .86); m[y, x] = np.clip(c, 0, 1) ** (1 / 1.6); o_.append(m)
    return Image.fromarray((np.concatenate(o_, 1) * 255).astype(np.uint8))
def planche(L, nom):
    A = [rend(L, YEUX[k], *CAD[k]) for k in YEUX]; W = Image.new("RGB", (A[0].width, A[0].height * 3 + 12)); W.paste(A[0], (0, 0)); [W.paste(a, (0, i * (a.height + 6))) for i, a in enumerate(A)]; W.save("images/zebre_%s.png" % nom); return W
if __name__ == "__main__": planche(scene() + coque_f(), sys.argv[1] if len(sys.argv) > 1 else "essai")
