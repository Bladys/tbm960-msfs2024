# -*- coding: utf-8 -*-
"""maille.py : maille de jeu de COQ_CASQUETTE, les deux cotes, chacun ajuste a SA paroi PP6 (gorge noire reguliere). Lit bout.npz (forme.py), centre.py, zone.npz (dump.py), casq_avant.npz (uvmes.py : la bosse HOMESAFE est gardee telle quelle). Ecrit maille.npz."""
import sys, numpy as np; from scipy.interpolate import RectBivariateSpline; import centre as C; from forme import K, unit, plan, U0, NU, NV, VERRE
IN = 25.4; b = np.load("bout.npz"); X, v, h = b["X"], b["v"], float(b["h"]); T0 = -U0 / h; Z = np.load("zone.npz")
R, OUV, PROF = 4.5, 1.5, 4.0                                                          # mm : arrondi du bord, largeur de la gorge, profondeur de son fond noir
_sp = [RectBivariateSpline(np.arange(NU + 1), np.arange(NV + 1), X[:, :, k], s=0) for k in range(3)]; vj = lambda j: np.interp(j, np.arange(NV + 1), v)
def base(t, j):
    t, j = np.asarray(t, float), np.asarray(j, float); o = np.zeros((len(t), 3)); g = t >= 0; o[g] = np.stack([s.ev(np.minimum(t[g], NU), j[g]) for s in _sp], 1)
    if (~g).any():
        tt, jj = t[~g], j[~g]; ut, it = np.unique(np.round(tt, 6), return_inverse=True); uj, ij = np.unique(np.round(jj, 6), return_inverse=True); Y = C.f(U0 + ut * h, vj(uj)); o[~g] = Y[it.ravel(), ij.ravel()]
    return o
def normale(t, j):
    e = .02; d = lambda a, b_: (a - b_); a = d(base(np.minimum(t + e, NU - .3), j), base(np.minimum(t - e, NU - .3 - 2 * e), j)); c = d(base(np.minimum(t, NU - .3), np.minimum(j + e, NV)), base(np.minimum(t, NU - .3), np.maximum(j - e, 0))); return -unit(np.cross(a, c))
def signee(P, T_):
    """distance signee (mm) aux triangles, positive cote normales, et normale au point le plus proche"""
    N = unit(np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0])); D, G = np.full(len(P), 1e3), np.zeros((len(P), 3)); a, ab, ac = T_[:, 0], T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]
    for s in range(0, len(P), 400):
        p = P[s:s + 400, None] - a[None]; d1, d2 = (p * ab).sum(2), (p * ac).sum(2); a11, a12, a22 = (ab * ab).sum(1), (ab * ac).sum(1), (ac * ac).sum(1); q = a11 * a22 - a12 ** 2 + 1e-18; u, w = (a22 * d1 - a12 * d2) / q, (a11 * d2 - a12 * d1) / q; dedans = (u >= 0) & (w >= 0) & (u + w <= 1); best = np.where(dedans, np.linalg.norm(p - u[..., None] * ab - w[..., None] * ac, axis=2), 1e9)
        for o, e in ((np.zeros_like(a), ab), (np.zeros_like(a), ac), (ab, ac - ab)): r = p - o; k = np.clip((r * e).sum(2) / ((e * e).sum(1) + 1e-18), 0, 1); best = np.minimum(best, np.linalg.norm(r - k[..., None] * e, axis=2))
        i = best.argmin(1); r_ = np.arange(len(i)); m = best[r_, i]; pro = best <= m[:, None] + 1e-4; g = (p * N).sum(2); g = np.where(pro, g, -1e9); k = g.argmax(1)      # arete saillante du montant : dehors des qu'une des deux faces voit le point
        D[s:s + 400] = m * np.sign(g[r_, k]); G[s:s + 400] = N[k]
    return D * IN, G
def mur(c):
    T_ = np.concatenate([Z[k] for k in Z.files if k.startswith("CAB|CABINE_MESH")]).astype(float); T_ = T_ * [c, 1, 1]; T_ = T_[:, ::-1] if c < 0 else T_; g = (T_[:, :, 0].max(1) > 19.5) & (T_[:, :, 1].min(1) < 21) & (T_[:, :, 1].max(1) > 10.8) & (T_[:, :, 2].min(1) < -111) & (T_[:, :, 2].max(1) > -122); T_ = T_[g]; n = unit(np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0])); return T_[n[:, 0] < .25]       # sans les retours caches
TOL = sys.argv[1] if len(sys.argv) > 1 else .30
JC = 27      # couture de grain (deux feuilles : dessous et dessus), sous l'arete de la levre
s_ = lambda x, a, b_: (lambda y: y * y * (3 - 2 * y))(np.clip((np.asarray(x, float) - a) / (b_ - a), 0, 1))
_MONO = {}
def mono(M):
    """distance rendue decroissante vers la porte sur le dessus : une fois dans la paroi on n'en ressort plus (derriere la tranche du montant, la distance signee changeait de signe et laissait des eclats de cuir)"""
    if id(M) not in _MONO:
        from scipy.interpolate import LinearNDInterpolator, RegularGridInterpolator
        t = np.linspace(0, 60, 361); j = np.linspace(22, NV, 171); Q = base(np.repeat(t, len(j)), np.tile(j, len(t))); g = (Q[:, 1] > 16.8) & (Q[:, 0] > 19.4) & (Q[:, 2] < -115.4) & (Q[:, 2] > -121.5); Q = Q[g]; dq = dist0(Q, M)[0]
        x, a = np.arange(19.6, 22.6, .012), np.arange(-120.6, -115.6, .02); X, Y = np.meshgrid(x, a); I = LinearNDInterpolator(Q[:, [0, 2]], np.c_[dq, Q[:, 1]])(X, Y); D = np.where(np.isfinite(I[..., 0]), I[..., 0], 99.); Dm = np.minimum.accumulate(D, 1); _MONO[id(M)] = (M, RegularGridInterpolator((a, x), Dm, bounds_error=False, fill_value=99.), RegularGridInterpolator((a, x), np.where(np.isfinite(I[..., 1]), I[..., 1], -99.), bounds_error=False, fill_value=-99.))
    return _MONO[id(M)][1:]
def dist(P, M):
    d, G = dist0(P, M); g = (P[:, 1] > 17.2) & (P[:, 0] > 19.7) & (P[:, 2] < -115.7) & (P[:, 2] > -120.5)
    if g.any(): f, y = mono(M); q = P[g][:, [2, 0]]; m_ = f(q); s = (np.abs(y(q) - P[g, 1]) < np.where(P[g, 1] > 17.9, .30, .06)) & (m_ < d[g] - .15); w = np.flatnonzero(g)[s]; d[w] = m_[s]
    return d + 60 * s_(P[:, 2], -116.05, -115.55) * (P[:, 1] > 17.0), G
def dist0(P, M):
    g = (P[:, 0] > 19.3) & (P[:, 1] < 20) & (P[:, 2] < -112.6); d, G = np.full(len(P), 99.), np.zeros((len(P), 3)); d[g], G[g] = signee(np.c_[P[g, 0], np.maximum(P[g, 1], 11.98), P[g, 2]], M); k_ = g & (P[:, 1] < 13.2); xp = np.interp(P[:, 1], [11.0, 11.5, 12, 13, 13.3], [22.56, 22.54, 22.53, 22.46, 22.44]); d = np.where(k_ & (P[:, 0] > xp), np.minimum(d, (xp - P[:, 0]) * IN), d); return d, G
def fond(d): x = np.clip(R - d, 0, R - OUV); y = R - np.sqrt(R * R - x * x); return np.where(d >= OUV, y, np.where(d < OUV - .2, PROF, y + (PROF - y) * (OUV - d) / .2))
def dfond(d): d = np.maximum(d, OUV); x = np.clip(R - d, 0, R - OUV); return -x / np.sqrt(R * R - x * x)
RP = 2.5
def pied(P, j): return (plan(P[:, 1]) - P[:, 2]) * IN / 1.006, s_(P[:, 0], 18.7, 19.4) * (np.asarray(j) < 16)      # le pied seulement, pas le dessus qui repasse au-dela du plan de la planche
def fpied(d): x = np.clip(RP - np.maximum(d, .15), 0, RP); return RP - np.sqrt(RP * RP - x * x)
def choix(Q, tol, force=()):
    """rangs a garder pour que la corde reste a moins de tol (Q : rangs, points, 3)"""
    n = len(Q); G = sorted({0, n - 1} | set(force)); 
    def coupe(a, c):
        if c - a < 2: return []
        w = (np.arange(a, c + 1) - a)[:, None, None] / (c - a); e = np.linalg.norm(Q[a:c + 1] - Q[a] * (1 - w) - Q[c] * w, axis=2)
        m = e.max(1)
        if m.max() < tol: return []
        k = a + (c - a) // 2 if c - a < 6 else a + int(np.clip(m.argmax(), 1, c - a - 1)); return coupe(a, k) + [k] + coupe(k, c)
    return np.array(sorted(set(G) | {k for a, c in zip(G[:-1], G[1:]) for k in coupe(a, c)}))
def coupe_niveau(tj, F, val, L, f, tol):
    """insere la ligne f = L dans les triangles"""
    s = np.where(np.abs(val - L) < tol, 0, np.sign(val - L)).astype(int); E = {}; tj = list(map(tuple, tj)); val = list(val); cou = []
    for a, b_, c in F:
        for p, q in ((a, b_), (b_, c), (c, a)):
            if s[p] * s[q] < 0 and (min(p, q), max(p, q)) not in E: E[(min(p, q), max(p, q))] = len(cou); cou.append((min(p, q), max(p, q)))
    if not cou: return np.array(tj), F, np.array(val)
    A = np.array(tj); I = np.array(cou); lo, hi = np.zeros(len(I)), np.ones(len(I)); pa, pb = A[I[:, 0]], A[I[:, 1]]; va = np.array(val)[I[:, 0]] - L
    for _ in range(14): m = (lo + hi) / 2; w = f(pa + (pb - pa) * m[:, None]) - L; g = w * va > 0; lo = np.where(g, m, lo); hi = np.where(g, hi, m)
    m = np.clip((lo + hi) / 2, .03, .97); N0 = len(A); A = np.r_[A, pa + (pb - pa) * m[:, None]]; V2 = np.r_[val, np.full(len(I), L)]; o = []
    for t in F:
        k = [E.get((min(t[i], t[(i + 1) % 3]), max(t[i], t[(i + 1) % 3]))) for i in range(3)]; nb = sum(x is not None for x in k)
        if nb == 0: o.append(tuple(t)); continue
        if nb == 1: i = [x is not None for x in k].index(True); a, b_, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; n = N0 + k[i]; o += [(a, n, c), (n, b_, c)]
        else: i = [x is None for x in k].index(True); a, b_, c = t[i], t[(i + 1) % 3], t[(i + 2) % 3]; n1, n2 = N0 + k[(i + 1) % 3], N0 + k[(i + 2) % 3]; o += [(n1, c, n2), (a, b_, n1), (a, n1, n2)]
    return A, np.array(o), V2
# ------------------------------------------------------------------ la bosse HOMESAFE : le dessus se souleve, pente nulle a la rive et a l'avant
from scipy.interpolate import PchipInterpolator; from scipy.ndimage import gaussian_filter1d; XB, AF = 5.6, -106.5
_x = np.linspace(-9, 9, 1801); _p = PchipInterpolator([0, .45, .9, 1.35, 1.8, 2.2, 2.75, 3.3, 3.9, 4.5, 5.1, 5.6, 9], [1.62, 1.60, 1.51, 1.36, 1.16, .965, .70, .455, .235, .095, .022, 0, 0])(np.abs(_x)); _p = gaussian_filter1d(_p, 22); _p -= np.interp(XB, _x, _p); _p = np.maximum(_p, 0) * s_(np.abs(_x), XB, XB - .5); _q = np.gradient(_p, _x)
def bosse_h(P):
    """hauteur (pouces) et gradient (x, a) de la bosse au-dessus du dessus nu"""
    w = np.clip((P[:, 2] - -119.17) / (AF + 119.17), 0, 1); f = 1 - w ** 3 * (w * (w * 6 - 15) + 10); df = -30 * w ** 2 * (1 - w) ** 2 / (AF + 119.17); return np.interp(P[:, 0], _x, _p) * f, np.interp(P[:, 0], _x, _q) * f, np.interp(P[:, 0], _x, _p) * df
def souleve(P, n):
    h, gx, ga = bosse_h(P); return P + np.c_[0 * h, h, 0 * h], unit(n - n[:, 1:2] * np.c_[gx, 0 * h, ga]), h
# ------------------------------------------------------------------ la grande nappe
def nappe(c):
    M = mur(c); td = np.r_[np.linspace(T0, 0, 49)[:-1], np.arange(0, 88), np.arange(88, NU + .1, .5)]; jd = np.arange(NV + 1.); D = base(np.repeat(td, len(jd)), np.tile(jd, len(td))).reshape(len(td), len(jd), 3); D[:, JC:, 1] += bosse_h(D[:, JC:].reshape(-1, 3))[0].reshape(len(td), -1); tol = .3 / IN; k0 = 48; k1 = k0 + 45; ti = np.r_[td[:k0], np.arange(0., 45, 3), td[k1:][choix(D[k1:], tol)]]; ji = jd[choix(np.moveaxis(D, 1, 0), tol, (JC,))]; ji = np.r_[ji[ji < JC], np.arange(JC, 32), np.arange(32, NV + 1, 2)];      # le dessus : grille reguliere, jamais allegee (reflets sans cassure)
    print("stations", len(ti), "rangs", len(ji))
    A = np.array([(a, b_) for a in ti for b_ in ji]); m, n = len(ti), len(ji); I = np.arange(m * n).reshape(m, n); P = base(*A.T); F = []
    for i in range(m - 1):
        for j in range(n - 1):
            a, b_, d, e = I[i, j], I[i, j + 1], I[i + 1, j + 1], I[i + 1, j]; F += [(a, b_, d), (a, d, e)] if np.linalg.norm(P[a] - P[d]) <= np.linalg.norm(P[b_] - P[e]) else [(a, b_, e), (b_, d, e)]
    F = np.array(F); fd = lambda q: dist(base(*q.T), M)[0]; fp = lambda q: (lambda P_: np.where(pied(P_, q[:, 1])[1] > .02, pied(P_, q[:, 1])[0], 50.))(base(*q.T))
    def arr(F, A): P = base(*A.T); a = np.linalg.norm(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]), axis=1); return F[a > 1e-7]
    d = fd(A)
    for L in (8.0, R, 2.6, OUV, OUV - .2, -1.5): A, F, d = coupe_niveau(A, F, d, L, fd, .06); d = fd(A); F = arr(F, A)
    q = fp(A)
    for L in (RP, .9, .15): A, F, q = coupe_niveau(A, F, q, L, fp, .06); q = fp(A); F = arr(F, A)
    fj = lambda q: q[:, 1] - JC
    A, F, q = coupe_niveau(A, F, fj(A), 0., fj, .02); A[np.abs(A[:, 1] - JC) < .021, 1] = JC; F = arr(F, A)
    P = base(*A.T); d, G = dist(P, M); n = normale(*A.T); F = F[~(d[F] < -1.4).all(1)]
    x = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); s = (x * n[F].sum(1)).sum(1); print("faces a contresens", int((s < 0).sum()), "/", len(F)); F = F[:, ::-1] if (s < 0).mean() > .5 else F      # sens d'ensemble : la grille est orientee, on ne retourne jamais une face seule
    dp, kp = pied(P, A[:, 1]); df, dg = fond(d), fpied(dp) * kp; V = P - n * ((df + dg) / IN)[:, None]; Gt = G - n * (G * n).sum(1)[:, None]; Np = np.array([0, 0, -1.]) - n * -n[:, 2:3]; xp = np.clip(RP - np.maximum(dp, .15), 0, RP - .2); N1 = unit(n + (dfond(d) * (d < R))[:, None] * Gt + (-(xp / np.sqrt(RP ** 2 - xp ** 2)) * kp)[:, None] * Np)
    noir = (d[F].min(1) < OUV - .05) & (d[F].max(1) < OUV + .02); lot = noir.astype(int) + 2 * (A[F][:, :, 1].mean(1) > JC); H_ = lot >= 2; h_ = bosse_h(P)[0]; h_[h_ * IN < .02] = 0; li = np.flatnonzero((np.abs(A[:, 1] - JC) < 1e-9) & (h_ > 0)); du = np.arange(len(A)); du[li] = len(A) + np.arange(len(li)); F[H_] = du[F[H_]]      # la ligne arriere de la bosse a deux bords : la levre et le capot
    A, P, V, N1, n, d = (np.r_[z_, z_[li]] for z_ in (A, P, V, N1, n, d)); vh = np.unique(F[H_]); vh = vh[(P[vh, 0] < XB) & (bosse_h(P[vh])[0] * IN >= .02)]; mi = np.abs(P[:, 0]) < .02; V[mi, 0] = 0; N1[mi, 0] = 0; N1[mi] = unit(N1[mi]); V[vh], N1[vh], _ = souleve(V[vh], N1[vh]); n[vh] = N1[vh]; fig = np.zeros(len(A), bool); fig[li] = True; fig[len(A) - len(li):] = True
    ge = np.zeros_like(V); _, ig = np.unique(np.round(V * 25.4, 2), axis=0, return_inverse=True); ig = ig.ravel(); xg = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); xg[noir] = 0; [np.add.at(ge, ig[F[:, k_]], xg) for k_ in range(3)]; ge = unit(ge[ig] + 1e-15); mal = ((ge * N1).sum(1) < .75) & (np.linalg.norm(ge, axis=1) > .5) & (d > OUV - .05); N1[mal] = ge[mal]; print('normales reprises de la maille', int(mal.sum())); from allege import allege; W_, iv = np.unique(np.round(V * 25.4, 2), axis=0, return_inverse=True); q0 = len(F); u_ = np.zeros(len(W_), int); u_[iv.ravel()] = np.arange(len(V)); fig = np.bincount(iv.ravel(), fig) > 0; fig = fig[iv.ravel()]; F = u_[iv.ravel()][F]; g = (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2]); F, noir = F[g], lot[g]; ce = (A[:, 0] <= 45) & (A[:, 1] > JC + .5) & (d > 9) & (np.abs(A[:, 1] - np.round(A[:, 1])) < 1e-6); ang = 34.; to = np.full(len(A), float(TOL)); bl = (np.abs(V[:, 0]) < .02) | fig | ce; F, noir = allege(V, N1, F, noir, to, bloque=bl, angle=ang); F, noir = allege(V, N1, F, noir, to * .6, bloque=bl, angle=ang); haut = noir >= 2; noir = noir % 2 == 1; gn = unit(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])); c_ = (gn[:, None] * N1[F]).sum(2).min(1); print('normale / face, pires cosinus hors gorge', np.sort(c_[~noir])[:8].round(2), 'sous .8 :', int((c_[~noir] < .8).sum())); print('allege', q0, '->', len(F)); return dict(A=A, P=P, V=V, N=N1, n=n, F=F, noir=noir, haut=haut, d=d)
def dos_de_bosse(r, B):
    """face arriere : du cadre de la plaque au bord du capot, arrondie ; colonnes = sommets du bord (cote x > 0)"""
    v = np.unique(r["F"][r["haut"]]); v = v[(np.abs(r["A"][v, 1] - JC) < 1e-9) & (r["V"][v, 0] < XB + .4)]; v = v[np.argsort(r["V"][v, 0])]; E, NE = r["V"][v], r["N"][v]; k = np.flatnonzero(bosse_h(r["P"][v])[0] * IN >= .02)[-1] + 1; E, NE = E[:k + 1], NE[:k + 1]
    q = B[0].reshape(-1, 3); q = np.unique(np.round(q[np.abs(q[:, 2] + 119.33) < .004], 3), axis=0); q = q[q[:, 0] >= -.001]; q = q[np.argsort(np.arctan2(q[:, 0], q[:, 1] - 21.9))]; q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > .003]]; print("cadre de la plaque", q[:, :2].tolist()); lq = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; E, NE = E.copy(), NE.copy(); E[0, 0] = 0; NE[0, 0] = 0; NE[0] = unit(NE[0]); xc = 3.35; x = E[:, 0]; s = np.clip(x / xc, 0, 1) * lq[-1]; bo = np.stack([np.interp(s, lq, q[:, i]) for i in range(3)], 1); tg = np.stack([np.interp(s, lq, np.gradient(q[:, i], lq)) for i in range(2)], 1); ou = unit(np.c_[-tg[:, 1], tg[:, 0]]) ; ou = np.where((ou[:, 0] < 0)[:, None], -ou, ou); ou[0] = (0, 1); fl = s_(x, xc, E[-1, 0])[:, None]
    fin_ = E * [1, 0, 1] + np.c_[0 * x, base(np.interp(x, r["P"][v, 0][:k + 1], r["A"][v, 0][:k + 1]), np.full(len(x), float(JC)))[:, 1] - .012, 0 * x]; p0 = bo + np.c_[ou * .07, np.full(len(x), -.055)]; p0[:, 1] = np.maximum(p0[:, 1], np.interp(p0[:, 0], fin_[:, 0], fin_[:, 1]) - .02); p0 = p0 * (1 - fl) + fin_ * fl; b0 = bo * (1 - fl) + p0 * fl; h_ = np.linalg.norm(E - p0, axis=1)[:, None]; kk = np.minimum(.24, h_ * .5); p1 = p0 + (E - p0) * [1, 1, 0] * .55; dE = np.c_[0 * x, -NE[:, 2] / np.maximum(NE[:, 1], .2), np.ones(len(x))]; p2 = E - dE * kk; t = np.linspace(0, 1, 9)[:, None, None]; Z_ = (1 - t) ** 3 * p0 + 3 * t * (1 - t) ** 2 * p1 + 3 * t ** 2 * (1 - t) * p2 + t ** 3 * E; G = np.concatenate([b0[None], Z_]); V, N, F = grille_faces(G, lambda P: P * 0 + np.array([0, .3, -1.])); N[-len(x):] = NE; N[::len(x), 0] = 0; N = unit(N); return V, N, F, G
def grille_faces(G, sens):
    m, n = G.shape[:2]; I = np.arange(m * n).reshape(m, n); F = np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)]); V = G.reshape(-1, 3); x = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); g = np.linalg.norm(x, axis=1) > 1e-7; F, x = F[g], x[g]
    f = (x * sens(V[F].mean(1))).sum(1) < 0; F[f] = F[f][:, ::-1]; x[f] *= -1; N = np.zeros_like(V); [np.add.at(N, F[:, k], x) for k in range(3)]; return V, unit(N), F
VB = np.array([(-115.0, 23.05, 18.45), (-114.0, 23.30, 17.90), (-113.0, 23.65, 17.20), (-112.0, 24.0, 16.70), (-110.0, 24.20, 15.60), (-108.6, 24.29, 15.17), (-105.2, 23.52, 15.05), (-102.33, 21.91, 15.49), (-101.07, 20.51, 15.90)])
def noirs():
    """toile contre le verre, envers du dessus, dos cache le long du bandeau : noirs, meme dessin des deux cotes"""
    tb = np.r_[np.linspace(T0, 0, 19)[:-1], np.arange(0, 52, 4)]; o = []; e = base(tb, np.full(len(tb), float(NV))); g = tb < 0; ver = C.VER.copy(); S_ = ver + np.array([unit([-p[0] * .5, -9.0, -4.0]) for p in ver]) * np.interp(np.arange(15), [0, 8, 10, 12, 13, 14], [0, 0, .33, .30, .06, .0])[:, None] + np.interp(np.arange(15), [0, 8, 10], [1, 1, 0])[:, None] * [0, -.15, .22]; from scipy.interpolate import PchipInterpolator; q = np.zeros((len(tb), 3)); u = U0 + tb * h; q[g] = PchipInterpolator(np.arange(15.), S_, axis=0)(np.clip(u[g], 0, 14)); a = e[~g, 2]; o_ = np.argsort(VB[:, 0]); y = np.interp(a, VB[o_, 0], VB[o_, 2]) - .15; x = np.interp(a, VB[o_, 0], VB[o_, 1]) - .10; s9 = PchipInterpolator(np.arange(15.), S_, axis=0)(9.0); w = s_(a, a.max(), a.max() - 2.5)[:, None]; b_ = np.c_[x, y, a]; b_ = s9 + (e[~g] - e[~g][0]) * [1, 1, 1] if False else np.where(w < 1, (s9 + [0, 0, 0] + (a - a[0])[:, None] * [0, 0, 1] + np.c_[(e[~g] - e[~g][0])[:, 0], 0 * a, 0 * a]) * (1 - w) + b_ * w, b_)
    haut = b_[:, 1] > e[~g, 1] - .12; b_[haut] = e[~g][haut] + [.22, -.12, 0]; q[~g] = b_; o.append(grille_faces(np.stack([e, q], 1), lambda P: np.array([0, 60, -40.]) - P))
    te = np.r_[np.linspace(T0, 0, 19)[:-1], np.arange(0, 25, 3)]; je = np.interp([10.45, 11.0, 12.0, 13.0], v, np.arange(NV + 1)); P = base(np.repeat(te, 4), np.tile(je, len(te))); n = normale(np.repeat(te, 4), np.tile(je, len(te))); o.append(grille_faces((P - n * .10).reshape(len(te), 4, 3), lambda P: np.array([0, -20, -125.]) - P))
    td = np.r_[np.linspace(T0, 0, 25)[:-1], np.arange(0, 14, 1)]; c0 = base(td, np.zeros(len(td))); a0 = C.f(np.clip(U0 + td * h, 0, U0), np.array([0.0]))[:, 0]; a0[td > 0] = c0[td > 0] + (a0[(td <= 0)][-1] - base(np.array([0.]), np.array([0.]))[0]) * (1 - .8 * s_(td[td > 0], 0, 12))[:, None]; o.append(grille_faces(np.stack([a0, c0], 1), lambda P: P * 0 + np.array([0, 1., 0]))); return o
def bosse():
    z = np.load("casq_avant.npz"); T_, N, U, fi = z["T"].astype(float), z["N"], z["U"], z["fin"]; k = np.round(U.reshape(-1, 2) * 4096 * 4).astype(int); u, inv = np.unique(np.c_[k, np.repeat(fi, 3)], axis=0, return_inverse=True); inv = inv.reshape(-1, 3); p = np.arange(len(u))
    def r(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for a, b_, c in inv: p[r(a)] = r(b_); p[r(b_)] = r(c)
    L = np.array([r(a) for a in inv[:, 0]]); g = np.zeros(len(T_), bool); lots = []
    for l in np.unique(L):
        i = L == l; q = T_[i].reshape(-1, 3); 
        if fi[i][0] == 0 and np.abs(q[:, 0]).max() < 5 and np.abs(q[:, 0]).max() > .1: g |= i; lots.append((int(i.sum()), q.min(0).round(2).tolist(), q.max(0).round(2).tolist()))
    g &= ~np.isin(L, [l_ for l_ in np.unique(L[g]) if (L == l_).sum() > 200]); print("cadre et plaque de la bosse", int(g.sum()), "triangles ; ilots", lots); return T_[g], N[g], U[g], L[g]
if __name__ == "__main__":
    S = {}; E = []; B = bosse()
    for c, nom in ((1, "G"), (-1, "D")):
        r = nappe(c); [S.__setitem__(nom + "_" + k, x) for k, x in r.items()]; k = r["F"]; T_, N, f = r["V"][k], r["N"][k].copy(), r["noir"].astype(int); N[r["noir"]] = r["n"][k][r["noir"]]; z = np.array([c, 1, 1]); T_, N = T_ * z, N * z; T_, N = (T_, N) if c > 0 else (T_[:, ::-1], N[:, ::-1]); E.append((T_, N, f)); w = dos_de_bosse(r, B); [S.__setitem__(nom + "_dos_" + k, x) for k, x in zip("VNFG", w)]; t_, n_ = w[0][w[2]] * z, w[1][w[2]] * z; t_, n_ = (t_, n_) if c > 0 else (t_[:, ::-1], n_[:, ::-1]); E.append((t_, n_, np.zeros(len(t_), int))); print(nom, "triangles", len(k), "dont gorge noire", int(f.sum()))
    nb = 0
    for V, N, F in noirs():
        for c in (1, -1): z = np.array([c, 1, 1]); t, n = V[F] * z, N[F] * z; t, n = (t, n) if c > 0 else (t[:, ::-1], n[:, ::-1]); E.append((t, n, np.full(len(F), 2))); nb += len(F)
    S.update(B_T=B[0], B_N=B[1], B_U=B[2], B_L=B[3]); E.append((B[0], B[1], np.zeros(len(B[0]), int))); np.savez("maille.npz", **S, N_T=np.concatenate([e[0] for e in E[4:-1]]), N_N=np.concatenate([e[1] for e in E[4:-1]])); np.savez("essai.npz", T=np.concatenate([e[0] for e in E]), N=np.concatenate([e[1] for e in E]), F=np.concatenate([e[2] for e in E])); print("noirs caches", nb, "; total", sum(len(e[0]) for e in E))
