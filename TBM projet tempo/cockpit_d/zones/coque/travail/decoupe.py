# -*- coding: utf-8 -*-
"""decoupe.py : coupe les grands ilots de texture biscornus a leurs passages etroits, puis tourne chaque morceau dans son plus petit rectangle. Aucune deformation : les morceaux sont seulement deplaces.
uv (coins x 2, mm), fl (face de chaque coin) -> uv neuf"""
import numpy as np
def boite(p):
    """plus petit rectangle : aire, angle"""
    from math import pi
    best = None
    for t in np.arange(0, 90, 3) * pi / 180:
        c, s = np.cos(t), np.sin(t); w = np.ptp(p @ [c, s]) * np.ptp(p @ [-s, c])
        if best is None or w < best[0] * (1 if t == 0 else .985): best = (w, t)
    return best
def aires(uv, fl, n):
    st = np.flatnonzero(np.r_[True, fl[1:] != fl[:-1]]); nx = np.arange(len(fl)) + 1; nx[np.r_[st[1:], len(fl)] - 1] = st; o = uv[st][fl]; a = uv - o; b = uv[nx] - o; return np.abs(np.bincount(fl, a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], n)) / 2
def ilots(uv, vi, fl):
    """faces reliees par un sommet qui a les memes coordonnees de texture"""
    _, w = np.unique(np.c_[vi, np.round(uv * 20).astype(np.int64)], axis=0, return_inverse=True); w = w.ravel(); lab = np.arange(fl.max() + 1); st = np.flatnonzero(np.r_[True, fl[1:] != fl[:-1]])
    while True:
        m = np.full(w.max() + 1, 1 << 40); np.minimum.at(m, w, lab[fl]); n = np.minimum.reduceat(m[w], st); n = n[n]
        if (n == lab).all(): return np.unique(lab, return_inverse=True)[1].ravel()
        lab = n
def recolle(uv, vi, fl, P, mat, large=1.2):
    """les eclats (ilots plus etroits que large, en mm, ou minuscules) se reduisent a un point au milieu de la grande face la plus proche de meme finition : ni tache noire, ni recouvrement de la peinture voisine. P : position (mm) de chaque sommet ; mat : finition de chaque face"""
    il = ilots(uv, vi, fl); n = il.max() + 1; nf = len(il); F = aires(uv, fl, nf); A = np.bincount(il, F, n); mn, mx = np.full((n, 2), 1e18), np.full((n, 2), -1e18); lc = il[fl]
    for i in (0, 1): np.minimum.at(mn[:, i], lc, uv[:, i]); np.maximum.at(mx[:, i], lc, uv[:, i])
    e = A / np.maximum((mx - mn).max(1), 1e-6) < large; e |= A < 40; c = np.bincount(fl, minlength=nf).astype(float); cu = np.stack([np.bincount(fl, uv[:, i], nf) / c for i in (0, 1)], 1); cp = np.stack([np.bincount(fl, P[vi][:, i], nf) / c for i in range(3)], 1); uv = uv.copy(); nb = []; bon = ~e[il] & (F > 4)
    for f in np.flatnonzero(e[il]):
        g = np.flatnonzero(bon & (mat == mat[f]))
        if len(g): k = g[((cp[g] - cp[f]) ** 2).sum(1).argmin()]; uv[fl == f] = cu[k]; nb.append((f, k))
    # une face reduite a un point ne compte plus comme ilot : elle suit celui de sa grande voisine
    il2 = il.copy()
    for f in np.flatnonzero(e[il]):
        g = np.flatnonzero(bon & (mat == mat[f]))
        if len(g): il2[f] = il[g[((cp[g] - cp[f]) ** 2).sum(1).argmin()]]
    return uv, np.unique(il2, return_inverse=True)[1].ravel(), nb
def coupe(uv, fl, ilot, mini=2.5e4, seuil=.62, cout=14.0, prof=4):
    """ilot : numero d'ilot de chaque face"""
    n = len(ilot); A = aires(uv, fl, n); C = np.stack([np.bincount(fl, uv[:, i], n) / np.bincount(fl, minlength=n) for i in (0, 1)], 1); uv = uv.copy(); out = []; pile = [(np.flatnonzero(ilot == i), 0) for i in np.unique(ilot)]
    while pile:
        f, d = pile.pop(); dans = np.zeros(n, bool); dans[f] = True; c = dans[fl]; p = uv[c]; a = A[f].sum(); W, t = boite(p); fin = True
        if d < prof and a > mini and a / W < seuil:
            best = None
            for th in np.arange(0, 180, 9) * np.pi / 180:
                e = np.array([np.cos(th), np.sin(th)]); h = np.array([-e[1], e[0]]); x = C[f] @ e; px = p @ e; lo, hi = np.quantile(x, [.03, .97])
                cx = np.stack([np.full(n, np.inf), np.full(n, -np.inf)]); np.minimum.at(cx[0], fl[c], px); np.maximum.at(cx[1], fl[c], px)
                for s in np.linspace(lo, hi, 26)[1:-1]:
                    g = x < s; a1 = A[f][g].sum()
                    if min(a1, a - a1) < .06 * a: continue
                    tr = f[(cx[0][f] < s) & (cx[1][f] > s)]; L = np.sqrt(A[tr]).sum() if len(tr) else 0; m = np.zeros(n, bool); m[f[g]] = True; q1, q2 = uv[m[fl]], uv[c & ~m[fl]]; w = boite(q1)[0] + boite(q2)[0] + cout * L
                    if best is None or w < best[0]: best = (w, f[g], f[~g])
            if best and best[0] < W * .86: pile += [(best[1], d + 1), (best[2], d + 1)]; fin = False
        if fin: out.append((f, c, t, a, W))
    x0 = 0.0
    for f, c, t, a, W in out:
        p = uv[c]; p = np.c_[p @ [np.cos(t), np.sin(t)], p @ [-np.sin(t), np.cos(t)]] if a > mini else p; p = p - p.min(0); uv[c] = p + [x0, 0]; x0 += np.ptp(p[:, 0]) + 50
    return uv, len(out), sum(o[3] for o in out) / sum(o[4] for o in out)
if __name__ == "__main__":
    import json; from PIL import Image, ImageDraw
    Z = np.load("uv_essai.npz"); F = np.load("nappes_essai.npz"); I = json.loads(bytes(F["info"]).decode()); im = Image.new("RGB", (1500, 1000), (20, 20, 24)); dr = ImageDraw.Draw(im); X = 0; Y = 0; ta = tb = tc = 0
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    for k, m in enumerate(I):
        if "%d_uv" % k not in Z.files or "CKP_VERRE" in m["fin"] or m["ile"] == "bouteille": continue
        q = F["%d_b_q" % k]; v = F["%d_b_v" % k] * 25.4; _, r = np.unique(np.round(v * .001 / 2e-6).astype(np.int64), axis=0, return_inverse=True); r = r.ravel(); px = float(Z["%d_px" % k][0]); u = Z["%d_uv" % k].astype(float) * 1024 / px; fl = np.concatenate([[i] * sum(r[q[l][j]] != r[q[l][j - 1]] for j in range(4)) for i, l in enumerate(Z["%d_src" % k])]).astype(int)
        _, w = np.unique(np.round(u * 20).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); nf = fl.max() + 1; il = connected_components(coo_matrix((np.ones(len(fl)), (fl, nf + w)), (nf + w.max() + 1,) * 2), directed=False)[1][:nf]; a = aires(u, fl, nf).sum()
        if a < 3e4: continue
        b0 = sum(boite(u[np.isin(fl, np.flatnonzero(il == i))])[0] for i in np.unique(il)); z, nm, rem = coupe(u, fl, il); ta += a; tb += b0; tc += a / rem; print("%-16s %-16s aire %6.0f cm2 : %.2f -> %.2f, %d morceaux (%d ilots)" % (m["noeud"], m["ile"], a / 100, a / b0, rem, nm, len(np.unique(il)))); e = .14
        if X + np.ptp(z[:, 0]) * e > 1480: X = 0; Y += 150
        rng = np.random.default_rng(k); c = tuple(int(x) for x in rng.integers(90, 255, 3)); [dr.polygon([tuple(p) for p in (z[fl == i] - z.min(0)) * e + [X + 5, Y + 5]], fill=c) for i in range(nf)]; X += np.ptp(z[:, 0]) * e + 10
    print("ensemble des grandes : %.2f -> %.2f" % (ta / tb, ta / tc)); im.save("images/suite.png")
