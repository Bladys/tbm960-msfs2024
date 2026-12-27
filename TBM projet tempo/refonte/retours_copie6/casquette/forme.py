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
# ------------------------------------------------------------ les deux rives (reprise du 27/12 : gros nez rond, bourrelet pose d'equerre sur la paroi)
PIED = [(17.25, 18.80), (18.35, 18.50), (19.15, 18.07), (19.80, 17.50), (20.38, 16.82), (20.86, 16.05), (21.25, 15.22), (21.54, 14.36), (21.74, 13.50), (21.84, 12.75), (21.88, 12.15), (21.99, 11.80), (22.20, 11.60), (22.45, 11.52), (22.72, 11.50)]
# contact sur la paroi (y, a) : dessus, nez, descente parallele au joint de porte, bout du bas
CONT = np.array([(19.04, -118.00), (19.10, -118.30), (19.03, -118.56), (18.81, -118.73), (18.48, -118.73), (18.08, -118.47), (17.5, -117.90), (17.0, -117.26), (16.5, -116.60), (16.0, -115.95), (15.5, -115.35), (15.0, -114.86), (14.5, -114.52), (14.0, -114.32), (13.5, -114.23), (13.0, -114.20), (12.5, -114.18), (12.1, -114.14), (11.82, -114.02), (11.62, -113.76)])
CAV = np.array([(22.35, 17.98, -115.85), (21.95, 18.42, -116.75), (21.45, 18.86, -117.45)])
LEVRE = [(18.7, 19.39, -119.52), (19.45, 19.20, -119.46), (20.05, 19.04, -119.29), (20.5, 18.91, -119.03)]
NL = 24
GLISSE = lambda x: np.clip((np.asarray(x) - .22) / .78, 0, 1) ** 1.7
NEZ = (18.74, -118.76)
UN = .52      # station du nez
s_ = lambda x, a, b: (lambda y: y * y * (3 - 2 * y))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def rives():
    c0 = C.f(np.array([U0 - .6, U0 - .3, U0]), np.array([1.0]))[:, 0]; q = np.array(PIED); a = plan(q[:, 1]) + .04; a[0] = -113.99; a[1] = -113.55; a[2] = plan(q[2, 1]) - .10; pied = np.r_[c0, np.c_[q, a]]; fp, lp, Qp = lisse_(pied)
    PW = K.point(np.array([K.flanc(float(v_), float(b_), 1)[0] for v_, b_ in CONT]), np.r_[-10., -9.5, -7., -5., np.full(len(CONT) - 4, -4.)])      # 4 mm derriere la paroi, cache
    ag = np.array([-103.0, -105, -107, -109, -111, -112.5, -113.8, -114.9]); yg = np.array([16.56, 16.58, 16.62, 16.70, 16.86, 17.04, 17.26, 17.54]); G = []
    for y, b in zip(yg, ag):
        t = rayon(VERRE, np.array([15.0, y, b]), np.array([1.0, 0, 0])); yy = y
        while t is None and yy < 21: yy += .1; t = rayon(VERRE, np.array([15.0, yy, b]), np.array([1.0, 0, 0]))
        G.append((15 + t - .16 + (yy - y) * .55, y, b))
    G = np.array(G); b0 = C.f(np.array([U0 - .6, U0 - .3, U0]), np.array([13.0]))[:, 0]
    bout = np.array([(22.72, 11.50, float(plan(11.50)) + .04)]); W = np.r_[b0, G, CAV, PW, bout]; fw, lw, Qw = lisse_(W); return fp, lp, Qp, fw, lw, Qw, W, pied
def f_de(Q, P):
    """abscisse (0..1) du point de la courbe dense Q le plus proche de P"""
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; return l[np.linalg.norm(Q - np.asarray(P, float), axis=1).argmin()] / l[-1]
def grille(guide=.4, tours=3):
    from scipy.ndimage import gaussian_filter1d as gf
    fp, lp, Qp, fw, lw, Qw, W, pied = rives(); s0p, s0w = f_de(Qp, pied[2]), f_de(Qw, W[2]); pt = lambda y, a: paroi(np.array([y]), np.array([a]), -4.0)[0]; pl = lambda x, y: (x, y, float(plan(y)) + .04)
    if np.ndim(pt(18, -118)) > 1: pt_ = pt; pt = lambda y, a: pt_(y, a)[0]
    A = np.array([(0, s0p, s0w), (.20, f_de(Qp, (17.25, 18.80, -113.99)), f_de(Qw, W[6])), (.37, f_de(Qp, (18.05, 18.62, -113.6)), f_de(Qw, CAV[0])), (.46, f_de(Qp, (18.55, 18.42, -113.3)), f_de(Qw, pt(19.06, -118.15))), (UN, f_de(Qp, (19.05, 18.13, -113.0)), f_de(Qw, pt(*NEZ))), (.60, f_de(Qp, pl(19.72, 17.58)), f_de(Qw, pt(17.85, -118.35))), (.72, f_de(Qp, pl(20.68, 16.36)), f_de(Qw, pt(16.4, -116.47))), (.84, f_de(Qp, pl(21.48, 14.55)), f_de(Qw, pt(14.45, -114.49))), (.93, f_de(Qp, pl(21.85, 12.75)), f_de(Qw, pt(12.7, -114.19))), (1, 1.0, 1.0)]); print("correspondances\n", A.round(3)); u = np.linspace(0, 1, NU + 1); Sp, Sw = PchipInterpolator(A[:, 0], A[:, 1])(u), PchipInterpolator(A[:, 0], A[:, 2])(u)
    def adou(s): d = np.diff(s); d = gf(d, 4, mode="nearest"); s2 = np.r_[0, np.cumsum(d)]; return s[0] + s2 * (s[-1] - s[0]) / s2[-1]
    Sp, Sw = adou(Sp), adou(Sw); P0, P1 = fp(Sp), fw(Sw)
    # section de depart : serree dans le bourrelet
    vd = np.linspace(1, 13, 4000); q = C.f(np.array([U0]), vd)[0]; d = np.diff(q, axis=0); l = np.r_[0, np.cumsum(np.linalg.norm(d, axis=1))]; tg = unit(np.gradient(q, axis=0)); ang = np.r_[0, np.cumsum(np.linalg.norm(np.diff(tg, axis=0), axis=1))]; m = l / l[-1] + .55 * ang / ang[-1]; v = np.interp(np.linspace(0, m[-1], NV + 1), m, vd); e_ = np.linalg.norm(C.f([U0], v)[0] - C.f([U0 - .1], v)[0], axis=1).mean() * 10; h = np.mean([np.linalg.norm(P0[1] - P0[0]), np.linalg.norm(P1[1] - P1[0])]) / e_; jl = int(np.abs(v - 8.0).argmin())
    X0 = C.f(np.array([U0 - 2 * h, U0 - h, U0]), v); n, k = NU + 1, NV + 1; N = (n + 2) * k; J = np.arange(N).reshape(n + 2, k)      # lignes -2, -1 : la nappe d'origine
    F = np.full((n + 2, k, 3), np.nan); F[:3] = X0; F[2:, 0], F[2:, -1] = P0, P1; F[2] = X0[2]; F[-1] = P0[-1]
    # paroi : pied exact, normale vers la cabine, sens "dehors" dans la paroi
    ici = u > UN - .09; iw = np.flatnonzero(ici); q_, _ = K.vers_carte(P1[iw]); S_ = K.point(q_); nw = np.zeros((n, 3)); nw[iw] = K.normale(q_); C_ = P1.copy(); C_[iw] = S_; tw = unit(np.gradient(P1, axis=0)); ou = unit(np.cross(tw, nw) + 1e-12); ou *= np.sign(ou[int(.62 * NU)] @ np.array([0, -.3, -1.0]))
    larg = np.linalg.norm(P1 - P0, axis=1); w0 = X0[2]; iN = int(round(UN * NU))
    t0 = unit(w0[1] - w0[0]); t1 = unit(w0[-1] - w0[-2]); k0 = s_(u, 0, .45)[:, None]; D0 = unit(t0 * (1 - k0) + unit(np.array([.10, .05, -1.0])) * k0); kg = s_(u, 0, .28)[:, None]; kw = s_(u, .36, .48)[:, None]; dg = unit(np.array([.80, -.42, .42])); D1 = unit((t1 * (1 - kg) + dg * kg) * (1 - kw) + np.where(ici[:, None], -nw, np.array([1.0, 0, 0])) * kw)
    m0 = np.linalg.norm(w0[1] - w0[0]) * NV; m1 = np.linalg.norm(w0[-1] - w0[-2]) * NV; ku = s_(u, .20, .50); M0 = (m0 * (1 - ku) + 1.15 * larg * ku) / NV; M1 = (m1 * (1 - ku) + np.interp(u, [UN, .62, .75, .9, 1], [1.7, 1.5, 1.05, .75, .5]) * ku) / NV
    en, lig = [], []; f_ = lambda a: np.asarray(a).ravel()
    en += [([f_(J[:-2]), f_(J[1:-1]), f_(J[2:])], [1, -2, 1], 1.0, None), ([f_(J[2:, :-2]), f_(J[2:, 1:-1]), f_(J[2:, 2:])], [1, -2, 1], 1.0, None), ([f_(J[:-1, :-1]), f_(J[1:, :-1]), f_(J[:-1, 1:]), f_(J[1:, 1:])], [1, -1, -1, 1], 2 ** .5, None)]
    def eq(idx, co, w, b=None): lig.append((idx, co, np.broadcast_to(np.asarray(w, float), (len(idx[0]),)), b))
    fin = 1 - s_(u, .965, 1.0); w_ = 5.0 * fin[1:-1] + .02; eq([J[3:-1, 1], J[3:-1, 0]], [1, -1], w_, (D0 * M0[:, None])[1:-1]); eq([J[3:-1, -1], J[3:-1, -2]], [1, -1], w_, (D1 * M1[:, None])[1:-1])
    # l'arete : de la levre d'origine au nez, ou elle touche la paroi d'equerre ; dans la grille elle glisse vers la rive de la paroi
    LE = lisse_([*C.f(np.arange(7.5, 9.8, .25), v[jl:jl + 1])[:, 0], *LEVRE, P1[iN]]); s9 = f_de(LE[2], w0[jl]); iu = np.arange(1, iN); x = iu / iN; jj = jl + (NV - jl) * GLISSE(x); j0 = np.minimum(np.floor(jj).astype(int), NV - 1); fr = jj - j0; g_ = jj < NV - 1.5; eq([J[iu + 2, j0][g_], J[iu + 2, j0 + 1][g_]], [(1 - fr)[g_], fr[g_]], np.full(int(g_.sum()), guide), LE[0](s9 + (1 - s9) * x)[g_])
    th = np.linspace(0, np.pi / 2, NV + 1); ib = np.flatnonzero((u > .62) & (u < .999)); wb = .02 * s_(u[ib], .62, .76) + .10 * s_(u[ib], .80, .92) + .5 * s_(u[ib], .93, .975)      # bourrelet de la descente : quart d'ellipse
    B_ = np.stack([P0[ib, None, 0] + (P1 - P0)[ib, None, 0] * (1 - np.cos(th)), P0[ib, None, 1] + (P1 - P0)[ib, None, 1] * (1 - np.cos(th)), P0[ib, None, 2] + (P1 - P0)[ib, None, 2] * np.sin(th) ** .9], -1); eq([f_(J[ib + 2][:, 1:-1])], [1], np.repeat(wb, NV - 1), B_[:, 1:-1].reshape(-1, 3))
    nd = 7; jd = np.flatnonzero((v > 9.2) & (v < 11.6)); ud = U0 + h * np.arange(nd + 1); Yd = C.f(ud, v[jd]); wd = .06 * (1 - np.arange(1, nd + 1) / (nd + 1)) ** 2; eq([f_(J[3:nd + 3][:, jd])], [1], np.repeat(wd, len(jd)), Yd[1:].reshape(-1, 3))      # le dessus garde d'abord la pente de la nappe d'origine
    nl = NL; jd = np.flatnonzero((v > 4.2) & (v < 9.0)); x = np.arange(1, nl + 1) / iN; Yd = w0[jd][None] + (LE[0](s9 + (1 - s9) * x) - LE[0](np.array([s9])))[:, None]; wd = .15 * s_(np.arange(1, nl + 1), nl + 1, 0) ** 2; eq([f_(J[3:nl + 3][:, jd])], [1], np.repeat(wd, len(jd)), Yd.reshape(-1, 3))      # le rouleau de la levre suit l'arete et se fond peu a peu
    def resout(lg):
        rows, cols, vals, rhs = [], [], [], []; r = 0
        for idx, co, w, b in lg:
            m_ = len(idx[0]); w = np.broadcast_to(np.asarray(w, float), (m_,)); [(rows.append(np.arange(r, r + m_)), cols.append(f_(i)), vals.append(np.broadcast_to(np.asarray(c, float), (m_,)) * w)) for i, c in zip(idx, co)]; rhs.append(np.zeros((m_, 3)) if b is None else b * w[:, None]); r += m_
        A_ = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), (r, N)); b = np.concatenate(rhs); Ff = F.reshape(-1, 3).copy(); fixe = ~np.isnan(Ff[:, 0]); lib = np.flatnonzero(~fixe); b = b - A_[:, np.flatnonzero(fixe)] @ Ff[fixe]; Al = A_[:, lib]; Ff[lib] = splu((Al.T @ Al).tocsc()).solve(Al.T @ b); return Ff.reshape(n + 2, k, 3)
    Y = resout(en + lig)
    for it in range(tours):      # memes contraintes, mais la flexion est mesuree avec les vraies longueurs des mailles : plus de bosses dues au serrage de la grille
        lis = lambda a, m: np.maximum(gf(gf(a, 1.5, axis=0, mode="nearest"), 1.5, axis=1, mode="nearest"), m); du, dv = lis(np.linalg.norm(np.diff(Y, axis=0), axis=2), .02), lis(np.linalg.norm(np.diff(Y, axis=1), axis=2), .015)      # du (n+1, k) ; dv (n+2, k-1)
        lv = np.c_[dv[:, :1], (dv[:, 1:] + dv[:, :-1]) / 2, dv[:, -1:]]; lu = np.r_[du[:1], (du[1:] + du[:-1]) / 2, du[-1:]]      # taille de cellule a chaque noeud
        a, b_ = du[:-1], du[1:]; e1 = ([f_(J[:-2]), f_(J[1:-1]), f_(J[2:])], [f_(b_), -f_(a + b_), f_(a)], f_(np.sqrt(lu[1:-1] * lv[1:-1]) * 2 / (a * b_ * (a + b_)))); a, b_ = dv[2:, :-1], dv[2:, 1:]; e2 = ([f_(J[2:, :-2]), f_(J[2:, 1:-1]), f_(J[2:, 2:])], [f_(b_), -f_(a + b_), f_(a)], f_(np.sqrt(lu[2:, 1:-1] * lv[2:, 1:-1]) * 2 / (a * b_ * (a + b_))))
        dU, dV = (du[:, 1:] + du[:, :-1]) / 2, (dv[1:] + dv[:-1]) / 2; e3 = ([f_(J[:-1, :-1]), f_(J[1:, :-1]), f_(J[:-1, 1:]), f_(J[1:, 1:])], [1, -1, -1, 1], f_(np.sqrt(2 / (dU * dV)))); Y = resout([(i_, c_, w * FLEX, None) for i_, c_, w in (e1, e2, e3)] + [(i_, c_, w / ECH, b) for i_, c_, w, b in lig])
    return Y[2:], v, h
FLEX, ECH = 1.0, .02      # raideur ; echelle des attaches dans la seconde passe
if __name__ == "__main__":
    X, v, h = grille(float(sys.argv[1]) if len(sys.argv) > 1 else .4); np.savez("bout.npz", X=X, v=v, h=h)
    q = np.stack([X[:-1, :-1], X[1:, :-1], X[1:, 1:], X[:-1, 1:]], 2).reshape(-1, 4, 3); t = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); n = np.cross(np.gradient(X, axis=0), np.gradient(X, axis=1)); n = unit(n); N = np.stack([n[:-1, :-1], n[1:, :-1], n[1:, 1:], n[:-1, 1:]], 2).reshape(-1, 4, 3); N = np.concatenate([N[:, [0, 1, 2]], N[:, [0, 2, 3]]])
    i = NU // 2; print("sens", n[i, NV // 3]); 
    if n[2, NV // 3] @ unit(np.cross(*(np.gradient(C.f([U0 - .1, U0], v), axis=k)[0, NV // 3] for k in (0, 1)))) < 0: print('ATTENTION : la nappe se retourne au raccord')
    t, N = t[:, ::-1], -N[:, ::-1]
    # la nappe d'origine, pour les vues
    uu = np.linspace(0, U0, 60); Y = C.f(uu, v); q = np.stack([Y[:-1, :-1], Y[1:, :-1], Y[1:, 1:], Y[:-1, 1:]], 2).reshape(-1, 4, 3); t2 = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); n2 = unit(np.cross(np.gradient(Y, axis=0), np.gradient(Y, axis=1))); M = np.stack([n2[:-1, :-1], n2[1:, :-1], n2[1:, 1:], n2[:-1, 1:]], 2).reshape(-1, 4, 3); M = np.concatenate([M[:, [0, 1, 2]], M[:, [0, 2, 3]]])
    t2, M = t2[:, ::-1], -M[:, ::-1]
    np.savez("essai.npz", T=np.r_[t, t2], N=np.r_[N, M]); print("pas en u", round(h, 3)); print("grille", X.shape, X.reshape(-1, 3).min(0).round(2), X.reshape(-1, 3).max(0).round(2))
