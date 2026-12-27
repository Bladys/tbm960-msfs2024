# -*- coding: utf-8 -*-
"""serre.py : rangement serre des ilots de texture (rectangles entiers, quart de tour permis, petits ilots loges dans les vides des grands).
Meme resultat que atelier.range_textures (poids o["densite"], 8 px entre ilots), avec plus de pixels par millimetre.
Essai du rangeur seul : python serre.py"""
import math, sys, time
import numpy as np


def grand_vide(M):
    """Plus grand rectangle vide d'un masque (True = plein). Rend (x0, y0, x1, y1) en cases."""
    h, w = M.shape; H = np.zeros(w + 1, int); best = (0, None)
    for y in range(h):
        H[:w] = np.where(M[y], 0, H[:w] + 1); pile = []
        for x in range(w + 1):
            d = x
            while pile and pile[-1][1] >= H[x]:
                x0, k = pile.pop(); a = k * (x - x0)
                if a > best[0]: best = (a, (x0, y - k + 1, x, y + 1))
                d = x0
            pile.append((d, H[x]))
    return best


def vides(tri, w, h, pas=1.0, nb=4, mini=250.0):
    """Rectangles libres dans l'emprise w x h (mm ponderes) d'un ilot fait des triangles tri (k, 3, 2)."""
    nx, ny = max(1, int(w / pas)), max(1, int(h / pas)); M = np.zeros((ny, nx), bool); gx, gy = (np.arange(nx) + .5) * w / nx, (np.arange(ny) + .5) * h / ny; mx, my = .75 * w / nx, .75 * h / ny
    for A, B, C in tri:                                  # triangle elargi d'une case : on ne loge rien contre la matiere
        x0, x1, y0, y1 = min(A[0], B[0], C[0]) - mx, max(A[0], B[0], C[0]) + mx, min(A[1], B[1], C[1]) - my, max(A[1], B[1], C[1]) + my; i = np.where((gx >= x0) & (gx <= x1))[0]; j = np.where((gy >= y0) & (gy <= y1))[0]
        if not len(i) or not len(j): continue
        X, Y = np.meshgrid(gx[i], gy[j]); s = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0]); s = 1 if s >= 0 else -1; ok = np.ones(X.shape, bool)
        for P, Q in ((A, B), (B, C), (C, A)): L = math.hypot(Q[0] - P[0], Q[1] - P[1]) + 1e-9; ok &= s * ((Q[0] - P[0]) * (Y - P[1]) - (Q[1] - P[1]) * (X - P[0])) / L >= -max(mx, my) * 1.42
        M[np.ix_(j, i)] |= ok
    out = []
    for _ in range(nb):
        a, r = grand_vide(M)
        if r is None or a * (w / nx) * (h / ny) < mini: break
        out.append((r[0] * w / nx, r[1] * h / ny, r[2] * w / nx, r[3] * h / ny)); M[r[1]:r[3], r[0]:r[2]] = True
    return out


def case(R, T, trous=None, marge=8, k=1.0):
    """Range les rectangles R (w, h en px, marge comprise) dans un carre T. trous : {i: vides en mm}. Rend les places (x, y, tourne) ou None."""
    F = np.array([[0, 0, T, T]], float); n = len(R); P = [None] * n; ordre = sorted(range(n), key=lambda i: (-max(R[i]), -min(R[i])))
    for i in ordre:
        w, h = R[i]; b = None
        for t, (a, c) in ((0, (w, h)), (1, (h, w))):
            dx, dy = F[:, 2] - F[:, 0] - a, F[:, 3] - F[:, 1] - c; g = (dx >= -1e-6) & (dy >= -1e-6)
            if not g.any(): continue
            s = np.where(g, np.minimum(dx, dy) * 1e4 + np.maximum(dx, dy), 1e18); j = int(np.argmin(s))
            if b is None or s[j] < b[0]: b = (s[j], F[j, 0], F[j, 1], t, a, c)
        if b is None: return None
        _, x, y, t, a, c = b; P[i] = (x, y, t); X = np.array([x, y, x + a, y + c]); q = (F[:, 0] < X[2] - 1e-6) & (F[:, 2] > X[0] + 1e-6) & (F[:, 1] < X[3] - 1e-6) & (F[:, 3] > X[1] + 1e-6); G = F[q]; N = [F[~q]]
        for u, v, m in ((2, 0, G[:, 0] < X[0]), (0, 2, G[:, 2] > X[2]), (3, 1, G[:, 1] < X[1]), (1, 3, G[:, 3] > X[3])): S = G[m].copy(); S[:, u] = X[v]; N.append(S)
        if trous and i in trous:                         # les vides de l'ilot redeviennent libres
            e = marge / 2; Y = []
            for x0, y0, x1, y1 in trous[i]:
                x0, y0, x1, y1 = x0 * k + e, y0 * k + e, x1 * k + e, y1 * k + e; z = (x + x0, y + y0, x + x1, y + y1) if not t else (x + (h - y1), y + x0, x + (h - y0), y + x1); Y.append(z)
            if Y: N.append(np.array(Y))
        F = np.vstack(N); F = F[(F[:, 2] - F[:, 0] > 9) & (F[:, 3] - F[:, 1] > 9)]; F = np.unique(np.round(F, 3), axis=0); m = len(F)
        if m > 1:
            D = (F[:, None, 0] >= F[None, :, 0]) & (F[:, None, 1] >= F[None, :, 1]) & (F[:, None, 2] <= F[None, :, 2]) & (F[:, None, 3] <= F[None, :, 3]); np.fill_diagonal(D, False); F = F[~D.any(1)]
    return P


def cherche(W, trous, taille=4096, marge=8, k0=3.0, k1=14.0, tours=11):
    """Plus grande echelle k (px par mm pondere) qui tient. W : (n, 2) en mm ponderes."""
    best = None
    for _ in range(tours):
        k = (k0 + k1) / 2; R = np.ceil(W * k + marge); P = case([tuple(r) for r in R], taille, trous, marge, k)
        if P: best = (k, P); k0 = k
        else: k1 = k
    return best


def range_serre(objs=None, marge=8, taille=4096, tranches=.6):
    """tranches : poids des longs rubans etroits (tranches de tole, au fond des joints de 1,1 mm), qui coutent surtout des marges."""
    import bpy
    import atelier as A
    objs = objs or [o for o in A.coll("BAS").objects if o.type == "MESH"]; vus = {}; t0 = time.time()
    for o in objs: vus.setdefault(o.data.name, o)
    W, TR, L = [], {}, []
    for o in vus.values():
        me = o.data; mi = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi); com = np.array([bool(m) and m.name in A.COMMUNES for m in me.materials] or [False]); g = ~com[np.minimum(mi, len(com) - 1)]
        if not g.any(): continue
        C = A._coins(me); I = A.ilots(C); fl = C["fl"]; lc = I[fl]; n = I.max() + 1; uv = np.array(C["uv"], float); a, u = np.bincount(I, C["a3"], n), np.bincount(I, np.abs(C["au"]), n); mn, mx = np.full((n, 2), 1e18), np.full((n, 2), -1e18)
        for i in (0, 1): np.minimum.at(mn[:, i], lc, uv[:, i]); np.maximum.at(mx[:, i], lc, uv[:, i])
        s = np.sqrt(np.maximum(a, 1e-9) / np.maximum(u, 1e-12)); s = np.where((s > .9) & (s < 1.1), 1.0, s) * float(o.get("densite", 1.0)); ok = np.bincount(I, g, n) > 0; e = (mx - mn) * s[:, None]; s = np.where((e.min(1) < 4.5) & (e.max(1) > 40), s * tranches, s); q = (uv - mn[lc]) * s[lc][:, None]; e = (mx - mn) * s[:, None]; num = np.full(n, -1)
        for i in np.where(ok)[0]:
            num[i] = len(W); W.append(e[i])
            if e[i].min() > 25 and e[i].prod() > 1500:      # un grand ilot : ses vides peuvent loger des petits
                fc = np.where(I == i)[0]; st = np.zeros(len(me.polygons), np.int32); tt = np.zeros(len(me.polygons), np.int32); me.polygons.foreach_get("loop_start", st); me.polygons.foreach_get("loop_total", tt); T = [(q[st[f]], q[st[f] + j], q[st[f] + j + 1]) for f in fc for j in range(1, tt[f] - 1)]; v = vides(T, *e[i])
                if v: TR[num[i]] = v
        L.append((o, q, num[lc], g[fl], uv))
    W = np.array(W); k, P = cherche(W, TR, taille, marge); b = (np.ceil(W * k) + marge).prod(1) / taille ** 2; lo, hi = W.min(1), W.max(1); r_ = (lo < 4.5 * tranches + .1) & (hi > 40 * tranches); gr = (~r_) & (W.prod(1) > 1500); pt = (~r_) & (~gr); print("place prise, marges comprises : rubans %d ilots %.0f %%, grands %d ilots %.0f %%, autres %d ilots %.0f %%" % (r_.sum(), 100 * b[r_].sum(), gr.sum(), 100 * b[gr].sum(), pt.sum(), 100 * b[pt].sum()), flush=True); X = np.array([p[:2] for p in P], float); R = np.array([p[2] for p in P], bool); dens = []
    for o, q, nl, gl, uv in L:
        i = np.maximum(nl, 0); r = R[i]; z = np.where(r[:, None], np.stack([W[i, 1] - q[:, 1], q[:, 0]], 1), q); y = (X[i] + marge / 2 + z * k) / taille; uv = uv.copy(); uv[gl] = y[gl]; A._ecrit(o.data, uv); C = A._coins(o.data); mi = np.zeros(len(o.data.polygons), np.int32); f = np.zeros(len(o.data.polygons), bool); f[C["fl"][gl]] = True; f &= C["a3"] > 1e-4
        if f.any(): x = math.sqrt(np.abs(C["au"][f]).sum() / C["a3"][f].sum()) * taille; o.data["px_mm"] = x; dens.append((x, C["a3"][f].sum()))
    dens = np.array(dens); m = float(np.sqrt((dens[:, 0] ** 2 * dens[:, 1]).sum() / dens[:, 1].sum())); print("rangement serre : %d mailles, %d ilots, %.2f px/mm au poids 1, moyenne %.2f (de %.2f a %.2f), remplissage %.0f %%, %.0f s" % (len(dens), len(W), k, m, dens[:, 0].min(), dens[:, 0].max(), 100 * (dens[:, 0] ** 2 * dens[:, 1]).sum() / taille ** 2, time.time() - t0), flush=True); return m


if __name__ == "__main__":
    g = np.random.default_rng(1); W = [(177, 93), (190, 131), (154, 106), (190, 70), (130, 80), (96, 106), (96, 106), (177, 47), (110, 72), (152, 56)] + [(114, g.uniform(8, 60)) for _ in range(28)] + [(g.uniform(8, 80), g.uniform(3, 22)) for _ in range(140)] + [(g.uniform(2, 14), g.uniform(2, 14)) for _ in range(200)]; W = np.array(W, float); t0 = time.time(); k, P = cherche(W, {1: [(12, 12, 130, 100)]}); print("k %.2f, surface %.0f mm2, remplissage des rectangles %.0f %%, %.1f s" % (k, W.prod(1).sum(), 100 * W.prod(1).sum() * k * k / 4096 ** 2, time.time() - t0))
    B = [];                                              # deux rectangles ne doivent jamais se toucher
    for (w, h), (x, y, t) in zip(W, P): a, b = (h, w) if t else (w, h); B.append((x + 4, y + 4, x + 4 + a * k, y + 4 + b * k))
    B = np.array(B); q = 0
    for i in range(len(B)):
        d = np.maximum(np.maximum(B[:, 0] - B[i, 2], B[i, 0] - B[:, 2]), np.maximum(B[:, 1] - B[i, 3], B[i, 1] - B[:, 3])); d[i] = 99
        if i != 1: d[1] = 99
        else: continue
        q = min(q, d.min() - 8) if i else d.min() - 8
    print("plus petit ecart moins 8 px : %.2f ; dans le carre : %s" % (q, B.min() >= 0 and B.max() <= 4096))
