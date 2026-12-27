# -*- coding: utf-8 -*-
"""forme.py : le bout gauche de la casquette (le droit en est le reflet), une seule nappe tendue entre le pied sur la planche, le pare-brise et la paroi PP6, collee a la nappe d'origine a la station U0. Ecrit bout.npz (grille fine). Pouces, repere H."""
import sys, numpy as np, scipy.sparse as sp; from scipy.sparse.linalg import splu; from scipy.interpolate import PchipInterpolator, CubicSpline
sys.dont_write_bytecode = True; T = "H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0, T + "refonte/porte6/src"); import peau as K, centre as C
unit = C.unit; U0 = 9.0; NU, NV = 96, 56
Z = np.load("zone.npz"); VERRE = np.concatenate([Z[k] for k in Z.files if "VITRE_PB_G" in k]).astype(float); PORT = K.C("porte_pilote")
def rayon(T_, o, d, loin=True):
    e1, e2 = T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]; h = np.cross(d, e2); a = (e1 * h).sum(1); f = 1 / np.where(np.abs(a) < 1e-12, np.nan, a); s = o - T_[:, 0]; u = f * (s * h).sum(1); q = np.cross(s, e1); v = f * (q @ d); t = f * (e2 * q).sum(1); g = (u >= -1e-4) & (v >= -1e-4) & (u + v <= 1.0001) & (t > 0); return t[g].min() if g.any() else None
def paroi(y, a, e=0.0): return K.point(np.array([K.flanc(float(v), float(b), 1)[0] for v, b in zip(y, a)]), np.full(len(y), e))
def bord_porte(y):
    P = PORT.p(np.linspace(0, PORT.longueur_mm, 6000)); g = (P[:, 2] > -122) & (P[:, 1] > 11); P = P[g]; o = np.argsort(P[:, 1]); return np.interp(y, P[o][:, 1], P[o][:, 2])
def lisse_(P, n=None, k=400):
    """courbe C2 par des points, parametree par sa longueur ; rend une fonction de [0, 1]"""
    P = np.asarray(P, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) ** .5)]; s = CubicSpline(t, P); q = s(np.linspace(0, t[-1], 3000)); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; return (lambda x: np.stack([np.interp(np.asarray(x) * l[-1], l, q[:, j]) for j in range(3)], -1)), l[-1], q
plan = lambda y: -113.18 + .1078 * (np.asarray(y) - 13.53)
# ------------------------------------------------------------ les deux rives
PIED = [(17.25, 18.80), (18.35, 18.50), (19.15, 18.07), (19.80, 17.50), (20.38, 16.82), (20.86, 16.05), (21.25, 15.22), (21.54, 14.36), (21.74, 13.50), (21.84, 12.75), (21.88, 12.15), (21.99, 11.80), (22.20, 11.60), (22.45, 11.52), (22.72, 11.50)]
def rives():
    c0 = C.f(np.array([U0 - .6, U0 - .3, U0]), np.array([1.0]))[:, 0]; q = np.array(PIED); a = plan(q[:, 1]) + .04; a[0] = -113.99; a[1] = -113.55; a[2] = plan(q[2, 1]) - .10; pied = np.r_[c0, np.c_[q, a]]; fp, lp, Qp = lisse_(pied)
    # paroi : a de la ligne visible, en fonction de y
    yw = np.array([18.52, 18.28, 17.95, 17.5, 17.0, 16.5, 16.0, 15.5, 15.0, 14.5, 14.0, 13.5, 13.0, 12.5, 12.1, 11.82, 11.62]); aw = np.array([-118.42, -118.62, -118.36, -117.76, -117.10, -116.44, -115.82, -115.24, -114.78, -114.47, -114.30, -114.22, -114.24, -114.24, -114.22, -114.10, -113.80]); PW = paroi(yw, aw, -4.0)      # 4 mm derriere la paroi, cache
    ag = np.array([-103.0, -105, -107, -109, -111, -112.5, -113.8, -114.9]); yg = np.array([16.56, 16.58, 16.62, 16.70, 16.86, 17.04, 17.26, 17.50]); G = []
    for y, b in zip(yg, ag):
        t = rayon(VERRE, np.array([15.0, y, b]), np.array([1.0, 0, 0])); yy = y
        while t is None and yy < 21: yy += .1; t = rayon(VERRE, np.array([15.0, yy, b]), np.array([1.0, 0, 0]))
        G.append((15 + t - .16 + (yy - y) * .55, y, b))
    G = np.array(G); print("bord contre le verre", G.round(2).tolist()); b0 = C.f(np.array([U0 - .6, U0 - .3, U0]), np.array([13.0]))[:, 0]
    cav = np.array([(22.35, 17.88, -116.0), (21.85, 18.27, -117.0), (21.45, 18.58, -117.85)]); bout = np.array([(22.72, 11.50, float(plan(11.50)) + .04)]); W = np.r_[b0, G, cav, PW, bout]; fw, lw, Qw = lisse_(W); return fp, lp, Qp, fw, lw, Qw, W, pied
def f_de(Q, P):
    """abscisse (0..1) du point de la courbe dense Q le plus proche de P"""
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; return l[np.linalg.norm(Q - np.asarray(P, float), axis=1).argmin()] / l[-1]
def grille(guide=.02):
    fp, lp, Qp, fw, lw, Qw, W, pied = rives(); s0p, s0w = f_de(Qp, pied[2]), f_de(Qw, W[2]); pt = lambda y, a: paroi(np.array([y]), np.array([a]), -4.0)[0]
    A = [(0, s0p, s0w), (.24, f_de(Qp, (17.25, 18.80, -113.99)), f_de(Qw, W[6])), (.42, f_de(Qp, (18.55, 18.42, -113.3)), f_de(Qw, W[10])), (.53, f_de(Qp, (19.35, 17.92, -112.75)), f_de(Qw, pt(18.52, -118.42))), (.61, f_de(Qp, (20.0, 17.28, -112.75)), f_de(Qw, pt(17.75, -118.08))), (.72, f_de(Qp, (20.75, 16.24, -112.85)), f_de(Qw, pt(16.4, -116.3))), (.84, f_de(Qp, (21.50, 14.5, -113.05)), f_de(Qw, pt(14.4, -114.44))), (.93, f_de(Qp, (21.86, 12.75, -113.23)), f_de(Qw, pt(12.7, -114.24))), (1, 1.0, 1.0)]; A = np.array(A); u = np.linspace(0, 1, NU + 1); Sp, Sw = PchipInterpolator(A[:, 0], A[:, 1])(u), PchipInterpolator(A[:, 0], A[:, 2])(u)
    from scipy.ndimage import gaussian_filter1d as gf
    def adou(s): d = np.diff(s); d = gf(d, 5, mode="nearest"); s2 = np.r_[0, np.cumsum(d)]; return s[0] + s2 * (s[-1] - s[0]) / s2[-1]
    Sp, Sw = adou(Sp), adou(Sw); P0, P1 = fp(Sp), fw(Sw)
    # section de depart : serree dans le bourrelet
    vd = np.linspace(1, 13, 4000); q = C.f(np.array([U0]), vd)[0]; d = np.diff(q, axis=0); l = np.r_[0, np.cumsum(np.linalg.norm(d, axis=1))]; tg = unit(np.gradient(q, axis=0)); ang = np.r_[0, np.cumsum(np.linalg.norm(np.diff(tg, axis=0), axis=1))]; m = l / l[-1] + .55 * ang / ang[-1]; v = np.interp(np.linspace(0, m[-1], NV + 1), m, vd); du = np.linalg.norm(P0[1] - P0[0]) + np.linalg.norm(P1[1] - P1[0]); e_ = np.linalg.norm(C.f([U0], v)[0] - C.f([U0 - .1], v)[0], axis=1).mean() * 10; h = np.mean([np.linalg.norm(P0[1] - P0[0]), np.linalg.norm(P1[1] - P1[0])]) / e_
    X0 = C.f(np.array([U0 - 2 * h, U0 - h, U0]), v); n, k = NU + 1, NV + 1; N = (n + 2) * k; ID = np.arange(N).reshape(n + 2, k)      # lignes -2, -1 : la nappe d'origine
    F = np.full((n + 2, k, 3), np.nan); F[:3] = X0; F[2:, 0], F[2:, -1] = P0, P1; F[2] = X0[2]; F[-1] = P0[-1]
    # tangentes imposees aux deux rives (premiere maille)
    L_ = np.linalg.norm(P1 - P0, axis=1); w0 = (C.f([U0], v)[0]); t0 = unit(w0[1] - w0[0]); t1 = unit(w0[-1] - w0[-2]); s = lambda x, a, b: (lambda y: y * y * (3 - 2 * y))(np.clip((x - a) / (b - a), 0, 1))
    k0 = s(u, 0, .45)[:, None]; arr = np.array([.0, .06, -1.0]); D0 = unit(t0 * (1 - k0) + arr * k0); pw = np.array([unit(p) for p in np.tile([[1.0, -.18, .12]], (n, 1))]); kg = s(u, .0, .30)[:, None]; kw = s(u, .40, .53)[:, None]; dg = unit(np.array([.80, -.42, .42])); D1 = unit((t1 * (1 - kg) + dg * kg) * (1 - kw) + np.array([1.0, -.05, .10]) * kw)
    da = np.abs(P1[:, 2] - P0[:, 2]); dx = np.linalg.norm((P1 - P0)[:, :2], axis=1); m0 = np.linalg.norm(w0[1] - w0[0]) * NV; m1 = np.linalg.norm(w0[-1] - w0[-2]) * NV; ku = s(u, .25, .55); M0 = (m0 * (1 - ku) + 1.75 * da * ku) / NV; M1 = (m1 * (1 - ku) + 1.15 * np.maximum(dx, .3) * ku) / NV
    rows, cols, vals, rhs = [], [], [], []; r = 0
    def eq(idx, co, w, b=None):
        nonlocal r; m_ = len(idx[0]); [(rows.append(np.arange(r, r + m_)), cols.append(np.asarray(i).ravel()), vals.append(np.broadcast_to(c * w, (m_,)))) for i, c in zip(idx, co)]; rhs.append(np.zeros((m_, 3)) if b is None else b * (w if np.ndim(w) == 0 else w[:, None])); r += m_
    J = ID; f_ = lambda a: a.ravel()
    eq([f_(J[:-2]), f_(J[1:-1]), f_(J[2:])], [1, -2, 1], 1.0); eq([f_(J[2:, :-2]), f_(J[2:, 1:-1]), f_(J[2:, 2:])], [1, -2, 1], 1.0); eq([f_(J[:-1, :-1]), f_(J[1:, :-1]), f_(J[:-1, 1:]), f_(J[1:, 1:])], [1, -1, -1, 1], 2 ** .5)
    fin = 1 - s(u, .965, 1.0); w_ = 6.0 * fin[1:-1] + .02; eq([J[3:-1, 1], J[3:-1, 0]], [1, -1], w_, (D0 * M0[:, None])[1:-1]); eq([J[3:-1, -1], J[3:-1, -2]], [1, -1], w_, (D1 * M1[:, None])[1:-1])
    if guide:      # arete mesuree sur les photos du 960 (LEV), ramenee devant la paroi
        jl = int(np.abs(v - 8.0).argmin()); L = lisse_([C.LEV[7], C.LEV[8], C.LEV[9], C.LEV[10], (19.55, 19.10, -119.40), (20.25, 18.80, -119.12), (20.75, 18.55, -118.80)]); s9 = f_de(L[2], C.f([U0], [v[jl]])[0, 0]); iu = np.arange(1, int(.50 * NU)); x = iu / (.50 * NU); cible = L[0](s9 + (1 - s9) * x); jj = jl + (NV - 5 - jl) * x ** 1.6; j0 = np.floor(jj).astype(int); fr = jj - j0; w_ = guide * (1 - .7 * x)      # l'arete glisse vers la rive de la paroi
        eq([J[iu + 2, j0], J[iu + 2, j0 + 1]], [1 - fr, fr], w_, cible)
    nd = 26; jd = np.flatnonzero((v > 9.2) & (v < 11.6)); ud = U0 + h * np.arange(nd + 1); Yd = C.f(ud, v[jd]); wd = .06 * (1 - np.arange(1, nd + 1) / (nd + 1)) ** 2; eq([J[3:nd + 3][:, jd].ravel()], [1], np.repeat(wd, len(jd)), Yd[1:].reshape(-1, 3))      # le dessus garde d'abord la pente de la nappe d'origine
    th = np.linspace(0, np.pi / 2, NV + 1); iu = np.flatnonzero((u > .79) & (u < .999)); wb = .22 * s(u[iu], .79, .90) + .9 * s(u[iu], .93, .975)      # le bourrelet du bas : section en quart d'ellipse, pleine jusqu'au bout
    B_ = np.stack([P0[iu, None, 0] + (P1 - P0)[iu, None, 0] * (1 - np.cos(th)), P0[iu, None, 1] + (P1 - P0)[iu, None, 1] * (1 - np.cos(th)), P0[iu, None, 2] + (P1 - P0)[iu, None, 2] * np.sin(th) ** .9], -1); eq([J[iu + 2][:, 1:-1].ravel()], [1], np.repeat(wb, NV - 1), B_[:, 1:-1].reshape(-1, 3))
    A_ = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), (r, N)); b = np.concatenate(rhs); Ff = F.reshape(-1, 3); fixe = ~np.isnan(Ff[:, 0]); lib = np.flatnonzero(~fixe); b = b - A_[:, np.flatnonzero(fixe)] @ Ff[fixe]; Al = A_[:, lib]; Ff[lib] = splu((Al.T @ Al).tocsc()).solve(Al.T @ b); return Ff.reshape(n + 2, k, 3)[2:], v, h
if __name__ == "__main__":
    X, v, h = grille(float(sys.argv[1]) if len(sys.argv) > 1 else .02); np.savez("bout.npz", X=X, v=v, h=h)
    q = np.stack([X[:-1, :-1], X[1:, :-1], X[1:, 1:], X[:-1, 1:]], 2).reshape(-1, 4, 3); t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); n = np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1)); n = unit(n); N = np.stack([n[:-1, :-1], n[1:, :-1], n[1:, 1:], n[:-1, 1:]], 2).reshape(-1, 4, 3); N = np.concatenate([N[:, [0, 1, 2]], N[:, [0, 2, 3]]])
    i = NU // 2; print("sens", n[i, NV // 3]); 
    if n[2, NV // 3] @ unit(np.cross(*(np.gradient(C.f([U0 - .1, U0], v), axis=k)[0, NV // 3] for k in (0, 1)))) < 0: print('ATTENTION : la nappe se retourne au raccord')
    t, N = t[:, ::-1], -N[:, ::-1]
    # la nappe d'origine, pour les vues
    uu = np.linspace(0, U0, 60); Y = C.f(uu, v); q = np.stack([Y[:-1, :-1], Y[1:, :-1], Y[1:, 1:], Y[:-1, 1:]], 2).reshape(-1, 4, 3); t2 = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); n2 = unit(np.cross(np.gradient(Y, axis=0), np.gradient(Y, axis=1))); M = np.stack([n2[:-1, :-1], n2[1:, :-1], n2[1:, 1:], n2[:-1, 1:]], 2).reshape(-1, 4, 3); M = np.concatenate([M[:, [0, 1, 2]], M[:, [0, 2, 3]]])
    t2, M = t2[:, ::-1], -M[:, ::-1]
    np.savez("essai.npz", T=np.r_[t, t2], N=np.r_[N, M]); print("pas en u", round(h, 3)); print("grille", X.shape, X.reshape(-1, 3).min(0).round(2), X.reshape(-1, 3).max(0).round(2))
