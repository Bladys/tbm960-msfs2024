# -*- coding: utf-8 -*-
"""mobiles.py : les pieces qui bougent, chacune dans son repere propre (origine sur l'axe). Rend {nom: (Piece mm, M repere -> H, parent)}."""
from forme import *
from cotes import *
from fit_pommeau import surface as _surf
from scipy.interpolate import CubicSpline
PLP, ALU, CUIR = "plastique_pommeau", "alu_tige", "cuir_pommeau"
# ------------------------------------------------------------------ surface du pommeau : table reguliere (a le long, b autour, a partir du dessus)
def _table(na=241, nb=720):
    s = np.linspace(0, 1, 1601); ph = np.radians(np.linspace(90, 450, 2881)); S, P = np.meshgrid(s, ph, indexing="ij"); X = _surf(P_POM, S.ravel(), P.ravel()).reshape(1601, 2881, 3); l = (np.linalg.norm(np.diff(X[:, 0], axis=0), axis=1) + np.linalg.norm(np.diff(X[:, 1440], axis=0), axis=1) + np.linalg.norm(np.diff(X[:, 720], axis=0), axis=1) + np.linalg.norm(np.diff(X[:, 2160], axis=0), axis=1)) / 4; L = np.r_[0, np.cumsum(l)]; sa = np.interp(np.linspace(0, L[-1], na), L, s); T = np.zeros((na, nb + 1, 3))
    for i, q in enumerate(sa):
        k = np.clip(np.searchsorted(s, q) - 1, 0, 1599); f = (q - s[k]) / (s[k + 1] - s[k]); c = X[k] * (1 - f) + X[k + 1] * f; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; d = d if d[-1] > 1e-6 else np.linspace(0, 1, len(c)); e = np.linspace(0, d[-1], nb + 1); T[i] = np.stack([np.interp(e, d, c[:, m]) for m in range(3)], 1)
    T[..., 0] *= -1; return T[..., [0, 2, 1]], L[-1]                                    # -> X droite, Y rayon, Z arriere
TAB, LONG = _table(); NA_, NB_ = TAB.shape[0] - 1, TAB.shape[1] - 1; PER = np.linalg.norm(np.diff(TAB, axis=1), axis=2).sum(1)
def S(ab):
    """(a, b) dans [0, 1] x [0, 1[ -> point du pommeau"""
    ab = np.atleast_2d(np.asarray(ab, float)); x, y = np.clip(ab[:, 0], 0, 1) * NA_, (ab[:, 1] % 1.0) * NB_; i, j = np.minimum(x.astype(int), NA_ - 1), np.minimum(y.astype(int), NB_ - 1); f, g = (x - i)[:, None], (y - j)[:, None]; return (TAB[i, j] * (1 - f) + TAB[i + 1, j] * f) * (1 - g) + (TAB[i, j + 1] * (1 - f) + TAB[i + 1, j + 1] * f) * g
def Nor(ab, h=2e-3):
    ab = np.atleast_2d(ab); a = np.clip(ab[:, 0], .01, .99); da = S(np.c_[np.minimum(a + h, 1), ab[:, 1]]) - S(np.c_[a - h, ab[:, 1]]); db = S(np.c_[a, ab[:, 1] + h]) - S(np.c_[a, ab[:, 1] - h]); n = np.cross(da, db); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; c = S(ab) - TAB.reshape(-1, 3).mean(0); return n * np.sign((n * c).sum(1))[:, None]
_PL = TAB[:, :-1].reshape(-1, 3); _AB = np.stack(np.meshgrid(np.arange(NA_ + 1) / NA_, np.arange(NB_) / NB_, indexing="ij"), -1).reshape(-1, 2)
def inv(P, axes=None, garde=None):
    """points -> (a, b) : au plus pres dans la direction donnee ; axes : 2 x 3, coordonnees a respecter (projection) ; garde : filtre sur la table"""
    P = np.atleast_2d(np.asarray(P, float)); A = np.eye(3) if axes is None else np.asarray(axes, float); Q = _PL @ A.T; q = P @ A.T; m = np.ones(len(Q), bool) if garde is None else garde(_PL); o = []
    for x in q:
        d = np.where(m, ((Q - x) ** 2).sum(1), 1e9); ab = _AB[d.argmin()].copy()
        for _ in range(12):
            h = 1e-3; f = (S(ab)[0] @ A.T) - x; J = np.stack([((S([ab[0] + (h if ab[0] < .5 else -h), ab[1]])[0] - S(ab)[0]) @ A.T) / (h if ab[0] < .5 else -h), ((S([ab[0], ab[1] + h])[0] - S(ab)[0]) @ A.T) / h], 1); st = np.linalg.lstsq(J, -f, rcond=None)[0]; st *= min(1, .02 / max(np.abs(st).max(), 1e-9)); ab = ab + st; ab[0] = np.clip(ab[0], .002, .998)
            if np.abs(st).max() < 1e-6: break
        o.append(ab)
    return np.array(o)
# couture du cuir, relevee sur B, D et E : (x gauche avion, t arriere, r)
COUT = np.array([(6.6, 16., 150.), (7.0, 21.5, 152.), (7.4, 25.7, 157.7), (7.7, 27.7, 163.7), (8.6, 27.3, 169.8), (10.2, 23.3, 174.), (12.9, 17.4, 177.2), (16.3, 8.8, 180.6), (19.4, 0, 183.4), (20.8, -6.5, 185.3), (20.5, -12.2, 186.9), (18.2, -17.2, 187.7), (14.2, -20.6, 188), (8.5, -22.6, 188), (0, -23.6, 188), (-10, -24., 187.8), (-20, -23.6, 187.8), (-27, -22.2, 187.8), (-32.6, -19., 187.7), (-37, -14.6, 187.3), (-39, -10., 186.6), (-39.1, -5., 185.3), (-38., .6, 183.6), (-35.6, 7.5, 181.4), (-32.2, 15.7, 178.), (-29.7, 22.7, 174.), (-28.2, 27., 169.5), (-27.5, 28.2, 165.), (-27., 27.3, 159.6), (-26.6, 22.6, 153), (-26., 16., 150.)])
def couture(n=600):
    """(a, b) du bord du cuir, courbe ouverte (elle finit sous le pommeau, contre la tige)"""
    P = COUT * [-1, 1, 1]; P = P[:, [0, 2, 1]]; L = cum(P); f = CubicSpline(L, P); Q = f(np.linspace(0, L[-1], n)); return inv(Q)
STAG = [10.9, -24.7, 12.1]                          # passage de la tige et de la gachette sous le pommeau : demi-largeur, avant, arriere
C_TOGA = np.array([-33.1, 164.4, -15.6]); C_ATD = np.array([16.5, 169., -36.4]); R_CAL = 22.5                      # boutons ; rayon de la calotte avant (figure 7.6.3)
NAB, CAL_AV, CAL_AR = (40, 80), (8, 3.2), (8, 2.2)       # forme basse : rangs de l'avant a l'arriere, colonnes autour ; pour les deux bouts, anneaux et pas (mm)
def _trou_tige(n): c = coins([(-STAG[0], STAG[1]), (STAG[0], STAG[1]), (STAG[0], STAG[2]), (-STAG[0], STAG[2])], [4, 4, 8.6, 8.6], n); return dens(c, 5. if n < 6 else 1.2)


def bloc_trou(I, J, ab):
    """indices de la grille qui entourent un trou"""
    a0, b0, a1, b1 = ab[:, 0].min(), ab[:, 1].min(), ab[:, 0].max(), ab[:, 1].max(); e = lambda K, x: float(np.interp(x, (K[1:] + K[:-1]) / 2, np.diff(K))); i0 = np.searchsorted(I, a0 - .35 * e(I, a0)) - 1; i1 = np.searchsorted(I, a1 + .35 * e(I, a1)); j0 = np.searchsorted(J, b0 - .3 * e(J, b0)) - 1; j1 = np.searchsorted(J, b1 + .3 * e(J, b1)); return max(i0, 1), min(i1, len(I) - 2), j0, j1


def _pas_courbe(n, axe, force=.55, base=.35):
    """n + 1 abscisses dans [0, 1], plus serrees la ou le pommeau tourne vite : le contour reste rond avec peu de triangles"""
    X = TAB if axe == 0 else np.concatenate([TAB[:, -2:-1], TAB], 1); d = np.diff(X, axis=axe); d /= np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-9); u = [slice(None)] * 2; v = [slice(None)] * 2; u[axe], v[axe] = slice(1, None), slice(None, -1)
    t = np.degrees(np.arccos(np.clip((d[tuple(u)] * d[tuple(v)]).sum(2), -1, 1))); m = X.shape[axe]; k = np.percentile(t if axe == 0 else t[24:-24], 85, axis=1 - axe); k = np.r_[k[:1], k, k[-1:]] if axe == 0 else np.r_[k, k[:1]]
    g = np.exp(-np.linspace(-2, 2, 13 if axe == 0 else 25) ** 2); g /= g.sum(); h = len(g) // 2; k = np.convolve(np.pad(k, h, mode="edge" if axe == 0 else "wrap"), g, "valid"); w = np.maximum(k / k.mean(), 0) ** force + base; c = np.r_[0, np.cumsum((w[1:] + w[:-1]) / 2)]; c /= c[-1]; x = np.interp(np.linspace(0, 1, n + 1), c, np.linspace(0, 1, len(c))); x[0], x[-1] = 0., 1.; return x


def _semis(avant, rmax, L, pas, base=.35):
    """points d'une calotte, en coordonnees polaires (mm) : sur chaque meridien, des ecarts d'angle egaux, donc des rangs serres sur l'arete de la calotte"""
    X = TAB[:, :-1] if avant else TAB[::-1, :-1]; m = int(np.ceil(rmax / LONG * NA_)); d = np.diff(X[:m + 2], axis=0); d /= np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-9); t = np.degrees(np.arccos(np.clip((d[1:] * d[:-1]).sum(2), -1, 1)))[:m]
    p = np.exp(-np.linspace(-2, 2, 41) ** 2); p /= p.sum(); t = np.stack([np.convolve(np.pad(x, 20, mode="wrap"), p, "valid") for x in t]); w = (t / t.mean()) ** .8 + base; c = np.vstack([np.zeros(w.shape[1]), np.cumsum(w, 0)]); r = np.arange(len(c)) * LONG / NA_; k = r <= rmax; out = []
    for l in range(1, L):
        rho = np.array([np.interp(l / L * np.interp(rmax, r, c[:, j]), c[:, j], r) for j in range(c.shape[1])]); per = 2 * np.pi * rho.mean(); n = max(5, int(round(per / pas))); q = 2 * np.pi * np.arange(c.shape[1]) / c.shape[1]; s_ = np.r_[0, np.cumsum(np.hypot(np.diff(np.r_[rho * np.cos(q), rho[0]]), np.diff(np.r_[rho * np.sin(q), 0.])))]; b = np.interp((np.arange(n) + .5 * (l % 2)) / n * s_[-1], s_, np.r_[q, 2 * np.pi]); z = np.interp(b, np.r_[q, 2 * np.pi], np.r_[rho, rho[0]]); out.append(np.c_[z * np.cos(b), z * np.sin(b)])
    return np.vstack(out)


def _pol(ab): ab = np.atleast_2d(ab); return np.c_[ab[:, 0] * LONG * np.cos(2 * np.pi * ab[:, 1]), ab[:, 0] * LONG * np.sin(2 * np.pi * ab[:, 1])]
def _apol(q): q = np.atleast_2d(q); return np.c_[np.hypot(q[:, 0], q[:, 1]) / LONG, (np.arctan2(q[:, 1], q[:, 0]) / (2 * np.pi)) % 1.0]
def pommeau(N):
    na, nb = NAB if N == 0 else (260, 640); I, J = (_pas_courbe(na, 0), _pas_courbe(nb, 1)) if N == 0 else (np.linspace(0, 1, na + 1), np.arange(nb + 1) / nb); G = S(np.stack(np.meshgrid(I, J, indexing="ij"), -1).reshape(-1, 2)).reshape(na + 1, nb + 1, 3); mq = np.ones((na, nb), bool); out = []; cen = TAB.reshape(-1, 3).mean(0); bas = lambda P: P[:, 1] < cen[1] - 6
    ht = _trou_tige(4 if N == 0 else 12); a1 = inv(np.c_[ht[:, 0], np.zeros(len(ht)), ht[:, 1]], [[1, 0, 0], [0, 0, 1]], bas); nt = Nor(inv(C_TOGA[None]))[0]; e1 = np.cross((0, 1, 0), nt); e1 /= np.linalg.norm(e1); e2 = np.cross(nt, e1); c0 = S(inv(C_TOGA[None]))[0]; cc = cercle(6.7, 24 if N == 0 else 72); a2 = inv(c0 + cc[:, :1] * e1 + cc[:, 1:] * e2, [e1, e2], lambda P: P[:, 0] < cen[0] - 10); q = STAG
    d0 = S(inv(C_ATD[None], [[1, 0, 0], [0, 1, 0]], lambda P: P[:, 2] < -24))[0]; dt = Nor(inv(d0[None], [[1, 0, 0], [0, 1, 0]], lambda P: P[:, 2] < -24))[0]; f1 = np.cross((0, 1, 0), dt); f1 /= np.linalg.norm(f1); f2 = np.cross(dt, f1); cd = cercle(6.6, 24 if N == 0 else 72); a3 = inv(d0 + cd[:, :1] * f1 + cd[:, 1:] * f2, [f1, f2], lambda P: P[:, 2] < -20)
    G = relief(G, I, J, c0, N == 1)
    f = lambda i, j: PLP
    if N == 1: co = couture(); dd = _dedans_cuir(co); ab = np.stack(np.meshgrid((I[1:] + I[:-1]) / 2, (J[1:] + J[:-1]) / 2, indexing="ij"), -1); k = dd(ab.reshape(-1, 2)).reshape(na, nb); f = lambda i, j: CUIR if k[i, j] else PLP
    sf = lambda q: _relief_pts(q, c0, N == 1); ic = int(np.searchsorted(I, R_CAL / LONG - 1e-9)); mq[:ic] = False
    out.append(region(_pol(np.c_[np.full(nb, I[ic]), J[:-1]]), [_pol(a3)], lambda q: sf(_apol(q)), PLP, dt, **(dict(points=_semis(True, I[ic] * LONG, *CAL_AV)) if N == 0 else dict(pas=1.4))))
    if N == 0:                                       # calotte arriere : pas de triangles effiles autour du pole
        ir = int(np.searchsorted(I, 1 - 4 / 35.)); mq[ir:] = False; t_ = 2 * np.pi * J[:-1]; r_ = (1 - I[ir]) * LONG; out.append(region(np.c_[r_ * np.cos(t_), r_ * np.sin(t_)], [], lambda q: sf(np.c_[1 - np.hypot(q[:, 0], q[:, 1]) / LONG, (np.arctan2(q[:, 1], q[:, 0]) / (2 * np.pi)) % 1.0]), PLP, (0, 0, 1), points=_semis(False, r_, *CAL_AR)))
    for ab_, pas in ((a1, 5.), (a2, 4.)):
        i0, i1, j0, j1 = bloc_trou(I, J, ab_); assert i0 >= ic, (i0, ic); mq[i0:i1, j0:j1] = False; B = [(I[i0], J[j]) for j in range(j0, j1)] + [(I[i], J[j1]) for i in range(i0, i1)] + [(I[i1], J[j]) for j in range(j1, j0, -1)] + [(I[i], J[j0]) for i in range(i1, i0, -1)]; m = ab_.mean(0); pm = float(np.interp(m[0], np.linspace(0, 1, len(PER)), PER)); out.append(region(B, [ab_], sf, PLP, Nor(m[None])[0], pas=pas if N == 0 else 1.6, ech=(LONG, pm)))
    out.append(grille(G, PLP, loin=cen, masque=mq, fins=f))
    # logement de la tige, puis des deux boutons
    b = sf(a1); P = np.stack([b, b + [0, .5, 0], np.c_[b[:, 0], b[:, 1] + 9., b[:, 2]]]); w = grille(P, "noir_mat", loin=P.mean((0, 1)), fj=True); w.retourne(); out.append(w); out.append(disque(P[-1], "noir_mat", (0, -1, 0)))
    for a_, c_, n_, h_ in ((a2, c0, nt, 5.2), (a3, d0, dt, 4.6)): b = sf(a_); hb_ = (b - c_) @ n_; u_ = b - c_ - hb_[:, None] * n_; rb_ = np.linalg.norm(u_, axis=1)[:, None]; u_ = u_ / rb_; rw = np.maximum(rb_ - .3, 6.42); P = np.stack([b, c_ + rw * u_ + (hb_ - .35)[:, None] * n_, c_ + rw * u_ + (hb_ - h_)[:, None] * n_]); w = grille(P, "noir_mat", loin=P.mean((0, 1)), fj=True); w.retourne(); out.append(w); out.append(disque(P[-1], "noir_mat", n_))
    n = 24 if N == 0 else 72; Mb = np.vstack([np.c_[np.stack([f1, f2, dt], 1), d0], [0, 0, 0, 1]]); out.append(tour([(6.2, -2.6), (6.2, .05), (5.95, .4), (5.2, .4), (4.95, .15), (4.95, -2.6)] if N == 0 else [(6.2, -2.6), (6.2, .05), (6.17, .2), (6.08, .32), (5.95, .4), (5.2, .4), (5.05, .33), (4.95, .15), (4.95, -2.6)], n, "noir_satin", haut=False).T(Mb))                          # embase ronde d'AT DISC
    return somme(out), (c0, nt, e1, e2), Mb


_CO = {}
def _co():
    if "c" not in _CO: _CO["c"] = couture()
    return _CO["c"]
def _dedans_cuir(co):
    """dans le cuir : interieur de la boucle (a, b), b recentre sur le dessus"""
    c = np.c_[co[:, 0], (co[:, 1] + .5) % 1.0]; 
    def f(ab): q = np.c_[ab[:, 0], (ab[:, 1] + .5) % 1.0]; from forme import _dedans; return _dedans(q, np.vstack([c, [c[-1, 0] - .07, 1.02], [1.05, 1.02], [1.05, -.02], [c[0, 0] - .07, -.02]]))
    return f
def _relief_pts(ab, c0, gorge=True):
    """surface haute : bourrelet du cuir, gorge de la couture, cuvette du bouton TO/GA"""
    ab = np.atleast_2d(ab); P = S(ab); n = Nor(ab); co = _co(); Q = S(co); from scipy.spatial import cKDTree; d, _ = cKDTree(Q).query(P); dd = _dedans_cuir(co)(ab); h = np.where(dd, .35 * (1 - np.exp(-(d / 2.2) ** 2)) , 0.) - (.75 * np.exp(-(d / .55) ** 2) if gorge else 0.); r = np.linalg.norm(P - c0, axis=1); h -= .9 * np.clip((9.9 - r) / 1.6, 0, 1) ** 2 * (3 - 2 * np.clip((9.9 - r) / 1.6, 0, 1)); return P + h[:, None] * n
def relief(G, I, J, c0, gorge=True): ab = np.stack(np.meshgrid(I, J, indexing="ij"), -1).reshape(-1, 2); P = _relief_pts(ab, c0, gorge).reshape(G.shape); P[0] = G[0]; P[-1] = G[-1]; P[:, -1] = P[:, 0]; return P


def points_couture(pas=2.55, d=2.6):
    """coutures : petits fils le long du bord, a d mm dans le cuir"""
    co = _co(); P = S(co); n = Nor(co); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; e = np.cross(n, T); m = S([[.45, 0.]])[0]; e *= np.sign((e * (m - P)).sum()); Q = P + d * e; q = inv(Q); Q = _relief_pts(q, np.array([999., 0, 0])); n = Nor(q); L = cum(Q); k = np.arange(pas, L[-1] - pas, pas); out = []; f = lambda x, A: np.stack([np.interp(x, L, A[:, i]) for i in range(3)], 1)
    for z in k: a, b = f([z - .42 * pas], Q)[0], f([z + .42 * pas], Q)[0]; g = f([z], n)[0]; g /= np.linalg.norm(g); lat = np.cross(b - a, g); lat /= np.linalg.norm(lat); t = np.linspace(0, 1, 7); C = a + (b - a) * t[:, None] + (np.sin(np.pi * t) * .34 - .12)[:, None] * g + ((t - .5) * .5)[:, None] * lat; out.append(tube(C, [.12, .24, .30, .32, .30, .24, .12], 6, "fil_noir"))
    return somme(out)


# ------------------------------------------------------------------ tige, toile qui l'entoure, gachette, boutons
TC, DEMI, LARG = -4.2, 15.9, 8.2
def _stade(n): a = np.linspace(-np.pi / 2, np.pi / 2, n + 1); d = DEMI - LARG; return np.r_[np.c_[LARG * np.cos(a), d + 0 * a][:0], np.c_[LARG * np.sin(a[::-1]) * 1.0, d + LARG * np.cos(a)], np.c_[-LARG * np.sin(a[::-1]) * 1.0, -d - LARG * np.cos(a)]]
def _barque(z, l=LARG, e=2.4): return l * np.clip(1 - np.abs((np.asarray(z, float) - TC) / DEMI) ** e, 0, 1) ** .8
TH_SILLON = 23.2; T_S0, T_S1 = 7.6, 47.5             # angle maximal du sillon ; debut et fin, en mm le long de l'arc derriere la tige
def _ouv(t): return .45 + 2.75 * (1 - np.clip((np.asarray(t, float) - T_S0) / (T_S1 - T_S0), 0, 1)) ** 1.25              # demi-ouverture des levres derriere la tige (V et J : 5,3 mm de large contre la tige, moins de 1 mm au bout)
def _tri(p):
    """coupe les quadrangles suivant la meme diagonale sur les deux faces d'une bande mince (depuis le coin de plus petit |x| + z)"""
    q = Piece(); q.v = p.v; q.f, q.uv, q.m = [], [], []
    for f, u, m in zip(p.f, p.uv, p.m):
        if len(f) == 3: q.f.append(f); q.uv.append(u); q.m.append(m); continue
        k = int(np.argmin([abs(p.v[i][0]) + p.v[i][2] for i in f])) % 2; f, u = list(f)[k:] + list(f)[:k], list(u)[k:] + list(u)[:k]; q.f += [tuple(f[:3]), (f[0], f[2], f[3])]; q.uv += [u[:3], [u[0], u[2], u[3]]]; q.m += [m, m]
    return q
def tige(N):
    from fixes import D_LEV
    n = 10 if N == 0 else 28; s = dens(_stade(n), 9. if N == 0 else 1.6); tau = s[:, 1] / DEMI; boat = np.c_[np.sign(s[:, 0]) * _barque(s[:, 1] + TC), s[:, 1]]; out = []; C = []; pied = RA - D_LEV(boat[:, 0]) + .9
    for r, k in [(pied, 1.), (RA + .4, 1.)] + [(RA + .4 + 9.1 * t, .5 + .5 * math.cos(np.pi * t)) for t in (.2, .4, .6, .8, 1.)] + [(RA + 25., 0.), (RA + 40, 0.)] if N == 0 else [(pied, 1.), (RA + .4, 1.)] + [(RA + .4 + 9.1 * t, .5 + .5 * math.cos(np.pi * t)) for t in np.linspace(.08, 1, 12)] + [(RA + 40, 0.)]:
        q = s * (1 - k) + boat * k; c = TC - .052 * (np.mean(r) - RA if k < .9 else 0) * (1 - k); z = q[:, 1] + c; r = np.broadcast_to(r, len(q)); C.append(np.stack([q[:, 0], r * (1 - k) + k * np.sqrt(np.maximum(r * r - z * z, 1)), z], 1))
    out.append(grille(np.array(C), ALU, loin=(0, RA + 15, 0), fj=True))
    # toile ecartee par la tige : une bande qui contourne l'avant, monte contre les flancs, puis s'effile le long du bord libre de chaque levre et y finit en pointe. Le 26/12 (retour de la copie 6) elle finissait coupee net, avec deux pointes anguleuses et un contour a facettes
    ze = TC + DEMI + 3.4; zs = TC - 2.; za = TC - DEMI * np.cos(np.linspace(0, np.pi / 2, 10 if N == 0 else 26))[:-1]; ar = TC + (ze - TC) * np.sin(np.linspace(0, np.pi / 2, 15 if N == 0 else 40)); Z = np.r_[za, ar]; F = np.array([0, .03, .10, .34, .64, .9, 1.]) if N == 0 else np.r_[0, .012, .03, .06, .10, np.linspace(.15, .9, 14), .95, .98, 1.]
    ls = lambda x: x * x * x * (x * (6 * x - 15) + 10)                                       # passage de 0 a 1 sans cassure de pente ni de courbure
    def larg_(z): x = np.clip((z - zs) / (ze - zs), 0, 1); return .42 + 5.08 * (1 - ls(x ** 1.15))
    def bord_(z): a_, b_ = float(_barque(z)) + .12, float(_ouv(z)) + .15; k = .9; h = min(1., max(0., .5 + .5 * (a_ - b_) / k)); return b_ + (a_ - b_) * h + k * h * (1 - h) if z > TC else a_          # la tige puis la levre ouverte, raccord arrondi
    def bande(sg):
        G = []
        for z0 in Z:
            L = []; w = larg_(z0); fin = ls(min(1., max(0., (z0 - (ze - 4.5)) / 4.5)))
            for f in F:
                if z0 < TC: tt = (z0 - TC) / DEMI; u = (LARG + .12 + w * f) * max(0., 1 - abs(tt) ** (2.4 - .2 * f)) ** .8; z = TC + (z0 - TC) * (1.004 + .012 * f); hi = 2.2
                else: z = z0; u = bord_(z) + w * f; hi = 1.12 + 1.08 * (.5 + .5 * math.cos(np.pi * min(1., max(0., (z - TC) / (DEMI - 4.)))))
                h = .12 + (hi - .12) * (.5 + .5 * math.cos(np.pi * f)); b = (1.15 if z0 < TC - 9 else .84) * min(1., max(0., (5.35 - u) / .5)); h = max(h, b, .30 if z0 < TC - 9 else 0.)                                                       # au-dessus du bourrelet du sillon
                if f < .1 and z0 > TC + 8: h = max(.84, h - .3 * (1 - f / .1) ** 2)
                h = h * (1 - fin) + (b + .1 if u < 5.35 else .1) * fin; r = RA - float(D_LEV(max(u, .5))) + h; L.append((sg * u, math.sqrt(r * r - z * z), z))
            G.append(L)
        # ourlet replie sous le bout et sous le bord libre : on ne voit pas l'envers de la bande depuis l'arriere
        G = np.array(G); jl = int(np.argmin(np.abs(F - .9))) + 1; ka = int((Z < TC + DEMI - 1.2).sum()) - 1; D = G[ka:, :jl].copy(); R_ = np.hypot(D[..., 1], D[..., 2]); u = np.abs(D[..., 0]); h = R_ - RA + D_LEV(np.maximum(u, .5)); o = np.where(u > 4.7, np.maximum(.5 * h, .06), .09); o[:, 0] = 0; o[-1] = 0; D[..., 1:] *= (1 - o / R_)[..., None]
        return _tri(grille(G, "toile", vers=(0, 1, 0))) + _tri(grille(D, "toile", vers=(0, -1, 0)))
    out += [bande(-1), bande(1)]; return somme(out)


def sillon(N):
    """les deux levres encore ouvertes derriere la tige : fond sombre et bourrelet au bord de chaque levre. Noeud a part : il suit la manette jusqu'a 23,2 degres, puis attend sous la tige."""
    from fixes import D_LEV
    T = np.linspace(T_S0, T_S1, 12 if N == 0 else 110); out = []; lt = 19.5; eb = lambda t: 2.1 * math.sqrt(max(0., 1 - ((t - T_S0) / (lt - T_S0)) ** 2))                        # bord du bras, en ellipse
    for sg in (-1, 1):
        G = []; K = []
        for t in T:
            d = float(_ouv(t)); q = (t - T_S0) / (T_S1 - T_S0); hs = min(1., .15 + (1 - q) * 5.); w = min(1.35, .5 + 4 * (1 - q)); pr = [(0., .15), (.8 * d, .15), (d - .1, .2), (d - .02, .2 + .3 * hs), (d + .22 * w, .16 + .52 * hs), (d + .6 * w, .14 + .42 * hs), (d + w, .11), (d + w - .06, .092), (d + .25 * w, .10)] if N == 0 else [(x, .15) for x in (np.r_[np.linspace(0, eb(t), 8), np.linspace(eb(t), .96 * d, 8)[1:]] if .02 < eb(t) < .94 * d else d * np.linspace(0, .96, 15))] + [(d + .3 * w - .32 * w * math.cos(a), .16 + .52 * hs * math.sin(a)) for a in np.linspace(.1, np.pi / 2, 9)] + [(d + .3 * w + .7 * w * math.sin(a), .11 + (.05 + .52 * hs) * math.cos(a)) for a in np.linspace(.2, np.pi / 2, 9)] + [(d + w - .06, .092), (d + .25 * w, .10)]
            r = [(u, RA - float(D_LEV(max(u, .5))) + h) for u, h in pr]; G.append([(sg * u, x * math.cos(t / RA), x * math.sin(t / RA)) for u, x in r]); K.append([u for u, _ in pr])
        nn = 2 if N == 0 else 14; bras = lambda i, j: T[i] < lt + 2 if N == 0 else (K[i][j] + K[i][j + 1]) / 2 < eb(T[i]); out.append(grille(np.array(G), "toile", vers=(0, 1, 0), fins=lambda i, j: "toile" if j >= nn else "bras_chromate" if bras(i, j) else "noir_mat"))
    return somme(out)


def gachette(N):
    e = 1.6; X0, X1 = 8.55, 10.15; out = []; c = .35 if N == 0 else .35
    prf = np.array([(-4.1, 125.), (-16., 124.8), (-22.4, 129.4), (-22.4, 147.), (-4.1, 147.)])                            # (t, r)
    for sg in (-1, 1):                               # joues
        kv = 14 if N == 0 else 48; p = pile(prf, [(c, 0), (0, c), (0, e - c), (c, e)] if N == 0 else [(c, 0), (.1, .1), (0, c), (0, e - c), (.1, e - .1), (c, e)], ALU, haut=False, bas=True); tv = cercle(2.6, kv, -11.7, 131.5); p = p + region(rentre(prf if aire(prf) > 0 else prf[::-1], c), [tv], lambda q: np.c_[q, np.full(len(q), e)], ALU, (0, 0, 1)) + puits(tv, [(0, e), (.18, e - .18), (.18, .35)], "noir_mat", "noir_mat"); M = np.eye(4); M[:3, :3] = [[0, 0, sg], [0, 1, 0], [1, 0, 0]]; M[0, 3] = sg * X0; out.append(p.T(M))
    # vis de la joue gauche et de la joue droite : tete creuse
    f = np.array([(-21.9, 129.6), (-24.6, 131.), (-26.4, 132.6), (-26.4, 137.2), (-24.4, 139.6), (-21.9, 142.)]); f = coins(f, [0, 1.5, .8, 2.5, 2.5, 0], 2 if N == 0 else 6); p = pile(f, [(.6, -X1 + .15), (0, -X1 + .75), (0, X1 - .75), (.6, X1 - .15)], ALU, bas=True); M = np.eye(4); M[:3, :3] = [[0, 0, 1], [0, 1, 0], [1, 0, 0]]; out.append(p.T(M))
    a, b = np.array([-28.7, 134.3]), np.array([-20.2, 131.6]); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]); k = 6 if N == 0 else 18; w = np.linspace(-np.pi / 2, np.pi / 2, k + 1); r = 2.45; ob = np.vstack([b + r * (np.cos(w)[:, None] * d + np.sin(w)[:, None] * n), a - r * (np.cos(w)[:, None] * d + np.sin(w)[:, None] * n)]); ob = ob if aire(ob) > 0 else ob[::-1]; x0 = X1 - .3
    for sg in (-1, 1): p = pile(ob, [(0, x0), (0, 16.8), (.3, 17.5), (1.0, 17.8)] if N == 0 else [(0, x0), (0, 16.6), (.1, 17.1), (.35, 17.5), (.65, 17.72), (1.0, 17.8)], ALU, bas=True); M = np.eye(4); M[:3, :3] = [[0, 0, sg], [0, 1, 0], [1, 0, 0]]; out.append(p.T(M))
    return somme(out)


def pose_z(c, n, haut=(0, 1, 0)):
    """repere local (Z = n) pose au point c"""
    n = np.asarray(n, float) / np.linalg.norm(n); y = np.asarray(haut, float); y = y - (y @ n) * n; y /= np.linalg.norm(y); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(y, n), y, n, c; return M


def bouton_rond(N, r=6.2): n = 24 if N == 0 else 72; return tour([(r, -3.2), (r, -1.55), (r - .5, -1.05), (r - 1.6, -.95), (2.2, -1.2), (.01, -1.25)] if N == 0 else [(r, -3.2), (r, -1.55), (r - .07, -1.3), (r - .2, -1.15), (r - .5, -1.05), (r - 1.6, -.95), (r - 3, -1.08), (2.2, -1.2), (.01, -1.25)], n, "caoutchouc")


def bouton_at(N):
    """AT DISC : petit cylindre qui sort de son embase, a l'avant du pommeau (figure 7.6.3, repere 4)"""
    n = 24 if N == 0 else 72; r = 4.6; return tour([(r, -2.4), (r, 3.5), (r - .3, 3.95), (r - .9, 4.2), (.01, 4.35)] if N == 0 else [(r, -2.4), (r, 3.3)] + [(r - .9 + .9 * math.cos(a), 3.3 + .9 * math.sin(a)) for a in np.linspace(.15, np.pi / 2, 8)] + [(2.4, 4.29), (1.2, 4.34), (.01, 4.35)], n, "caoutchouc")


# ------------------------------------------------------------------ volets
_PV = np.array([(105, 2385), (112, 2378), (115.5, 2364), (116, 2345), (113.5, 2300), (108, 2255), (99, 2215), (86, 2182), (69, 2158), (46, 2145), (20, 2140)], float)
def volets(N):
    d = np.c_[_PV[:, 0] / 11.9, (2385 - _PV[:, 1]) * 24. / 245.]; nk = 16 if N == 0 else 60; d = reech(np.stack([CubicSpline(cum(d), d[:, i])(np.linspace(0, cum(d)[-1], 60)) for i in (0, 1)], 1), nk, False); C = np.vstack([np.c_[-d[::-1, 0], d[::-1, 1]][::-1], d[::-1]])[::-1]; C = C if aire(C) > 0 else C[::-1]; y0 = 130.3; ep = lambda y: 1 - .42 * y / 24.
    ctr = np.array([0, 9.2]); ry = C - ctr; lg = np.linalg.norm(ry, axis=1); ry = ry / lg[:, None]; nm_ = (rentre(C, -.01) - C) / .01; co_ = np.clip((ry * nm_).sum(1) / np.maximum(np.linalg.norm(nm_, axis=1), 1e-9), .6, 1)
    def boucle(ret, z): c = ctr + ry * (lg - ret / co_)[:, None]; return np.c_[c[:, 0], c[:, 1] + y0, z * ep(c[:, 1])]                 # retrait le long des rayons : les coins ne se replient pas
    ka = 4 if N == 0 else 8; P = [boucle(1.7 - 1.7 * math.sin(a), -2.6 - 2.0 * math.cos(a)) for a in np.linspace(0, np.pi / 2, ka)] + [boucle(1.7 - 1.7 * math.sin(a), 2.6 + 2.0 * math.cos(a)) for a in np.linspace(np.pi / 2, 0, ka)]
    P = np.array(P); out = [grille(P, "blanc_casse", loin=(0, y0 + 12, 0), fj=True)]; n = len(C)
    for sg in (-1, 1):                               # faces et creux du pouce
        z = sg * 4.6; bo = P[-1] if sg > 0 else P[0]; dr = bo[:, :2] - [0, 9.2 + y0]; el = np.c_[dr / np.hypot(dr[:, 0] / 6.9, dr[:, 1] / 6.1)[:, None] + [0, 9.2 + y0], np.zeros(n)]; G = [bo]
        for t in ((.5, 1.) if N == 0 else np.linspace(.1, 1, 10)): q = bo * (1 - t) + el * t; q[:, 2] = z * ep(q[:, 1] - y0); G.append(q)
        for l in ((.86, .66, .40) if N == 0 else np.linspace(.96, .06, 14)): q = el.copy(); q[:, 0] *= l; q[:, 1] = (q[:, 1] - 9.2 - y0) * l + 9.2 + y0; q[:, 2] = z * ep(q[:, 1] - y0) - sg * 1.5 * (1 - l ** 2) ** 1.3; G.append(q)
        G = np.array(G); X = np.concatenate([G, G[:, :1]], 1); il = 3000. + 40. * sg; out.append(grille(G, "blanc_casse", vers=(0, 0, sg), fj=True, uv=(X[..., 0], X[..., 1]), ilot=il)); out.append(disque(G[-1], "blanc_casse", (0, 0, sg), ilot=il, uv2=np.c_[sg * G[-1][:, 0], G[-1][:, 1]]))
    k = 12 if N == 0 else 40; out.append(tube([(0, 113, 0), (0, 124, 0), (0, y0 + .6, 0)], 2.05, k, "chrome", bouts=(True, False))); return somme(out + secteur(N))


R_SECT = 119.5                                        # rayon du secteur : 7,5 mm sous la tole au plus haut
def secteur(N):
    """noix du levier, sous la porte (photo B : piece bichromatee jaune derriere la tige, puis piece verte apres un vide noir ; peinte en noir mat le 26/12 : la fente doit se lire noire et fermee, comme sur les photos J, V et G). Tourne avec le levier ; X a droite, Y le long de la tige, Z vers l'arriere"""
    out = []
    for a0, a1, x0, x1, f, r in ((-2.6, 5.8, -3.6, 9.4, "fente_noire", R_SECT), (9.1, 14.0, 3.6, 9.4, "fente_noire", R_SECT - 1.2)):
        a = np.radians(np.linspace(a0, a1, (4 if a0 < 0 else 3) if N == 0 else 24)); c, e = .5, 2.4; q = [(0., -e), (0., -c), (c, 0.)] if N == 0 else [(0., -e), (0., -c), (.07, -.2), (.2, -.07), (c, 0.)]
        S = [(x0 + u, w) for u, w in q] + [(x1 - u, w) for u, w in q[::-1]]; b = .5 / R_SECT; A = np.r_[a[0], a[0] + b, a[1:-1], a[-1] - b, a[-1]]
        G = []
        for i, t in enumerate(A):
            bout = i in (0, len(A) - 1); G.append([(x, (r + (min(w, -c) if bout else w)) * math.cos(t), (r + (min(w, -c) if bout else w)) * math.sin(t)) for x, w in S])
        G = np.array(G); g = grille(G, f, loin=(0, r - 60., (r - 60.) * math.sin((a0 + a1) / 2 * np.pi / 180))); out.append(g)
        for i in (0, -1): L = G[i]; n = np.array([0, -math.sin(A[i]), math.cos(A[i])]) * (-1 if i == 0 else 1); out.append(disque(L, f, n, F=[(0, 1, 2), (0, 2, 3, 5), (3, 4, 5)] if N == 0 else None))
    return out


def m_volets(): o = app(M_PONT, np.array([[U_TIGE, V_AXE_V, N_AXE_V]]))[0]; return cadre(o, EU, EN, -EV)
ANG_V = {p: math.degrees(math.atan((V_AXE_V - V_VOL[p]) / -N_AXE_V)) for p in V_VOL}                # rotation autour de X (droite) : + = vers l'arriere


# ------------------------------------------------------------------ volant de profondeur, basculeur, plume, selecteur
NB_CR, NB_CREUX = 432, 19
def volant(N):
    e = E_VOL / 2
    if N == 0:
        p = tour([(103.4, -e), (105.3, -e + .7), (R_VOL, -e + 1.6), (R_VOL, e - 1.6), (105.3, e - .7), (103.4, e)], 76, "volant_jante", haut=False) + tour([(60, e), (60, -e)], 38, "volant_fond", haut=False); K = 94. * np.c_[np.cos(2 * np.pi * np.arange(NB_CREUX) / NB_CREUX), np.sin(2 * np.pi * np.arange(NB_CREUX) / NB_CREUX)]
        for sg in (-1, 1):
            po = lambda q, s=sg: np.c_[q, s * (e - 2.9 * np.clip(1 - (np.linalg.norm(q[:, None] - K, axis=2).min(1) / 5.4) ** 2, 0, 1) ** .75)]; il = 4000. * (sg + 2); a = lambda c, h=(), pas=None: region(c, list(h), po, "volant_noir", (0, 0, sg), pas=pas, ilot=il); p = p + a(cercle(103.4, 76), [cercle(80., 38)] + [k + cercle(5.4, 10) for k in K], 15.) + region(cercle(80., 38), [cercle(60., 38)], po, "volant_fond", (0, 0, sg), ilot=il + 1500.)
            for k in K: p = p + a(k + cercle(5.4, 10), [k + cercle(4.2, 10)]) + a(k + cercle(4.2, 10), [k + cercle(1.7, 10)]) + a(k + cercle(1.7, 10))
    else:
        m = NB_CR * 6; t = 2 * np.pi * np.arange(m) / m; cr = .5 + .5 * np.cos(NB_CR * t); cr = np.clip(cr * 1.5 - .25, 0, 1); rr = np.r_[60., 70., 80., np.linspace(86, 103.4, 34)]; D = 2 * np.pi / NB_CREUX; dt = (t + D / 2) % D - D / 2; pr = []
        def creux(r): q = np.sqrt((94 * np.sin(dt)) ** 2 + (r - 94 * np.cos(dt)) ** 2); u = np.clip(1 - (q / 5.4) ** 2, 0, 1); return 2.9 * u ** .75
        for r in rr: pr.append((np.full(m, r), e - creux(r)))
        for r, z, k in ((104.2, e - .15, 0), (104.9, e - .45, 0), (105.45, e - .85, .4), (105.8, e - 1.25, .8), (R_VOL, e - 1.7, 1), (R_VOL, e - 3.5, 1), (R_VOL, 0, 1), (R_VOL, -e + 3.5, 1), (R_VOL, -e + 1.7, 1), (105.8, -e + 1.25, .8), (105.45, -e + .85, .4), (104.9, -e + .45, 0), (104.2, -e + .15, 0)): pr.append((r - .42 * k * (1 - cr), np.full(m, z)))
        for r in rr[::-1]: pr.append((np.full(m, r), -e + creux(r)))
        G = np.array([np.stack([r * np.cos(t), r * np.sin(t), z], 1) for r, z in pr]); p = grille(G, "volant_noir", fj=True); f = p.f[0]; q = np.cross(p.v[f[1]] - p.v[f[0]], p.v[f[2]] - p.v[f[0]])
        if q[2] < 0: p.retourne()
    M = np.eye(4); M[:3, :3] = [[0, 0, 1], [0, 1, 0], [-1, 0, 0]]; return p.T(M)                         # axe Z -> X
def m_volant(): return cadre(PV + [X_VOL / MM, 0, 0], EU, (0, 1, 0), (0, 0, -1))


R_AIL, Z_AIL, D_AIL = 66.0, -5.0, 19.5                                              # rayon du secteur, hauteur de sa crete sous le dessus, demi-angle (releves sur B)
def ailerons(N):
    """secteur de cylindre a nervure centrale ; X le long de l'ouverture, Y vers le haut, Z vers l'arriere, origine sur l'axe"""
    nv = [(5.0, -.02), (3.1, .55), (2.35, 1.9), (2.05, 3.65), (1.6, 4.1)] if N == 0 else [(5.6, 0.), (4.7, .06), (3.9, .3), (3.25, .8), (2.75, 1.5), (2.4, 2.35), (2.2, 3.2), (2.08, 3.7), (1.9, 3.95), (1.6, 4.1)]; x0 = nv[0][0]; a = np.radians(np.linspace(-D_AIL, -math.degrees(math.asin(x0 / R_AIL)), 7 if N == 0 else 36)); A = [(R_AIL * math.sin(t), R_AIL * math.cos(t)) for t in a[:-1]] + [(-x, math.sqrt(R_AIL ** 2 - x0 ** 2) + z if i else math.sqrt(R_AIL ** 2 - x0 ** 2)) for i, (x, z) in enumerate(nv)]; hb = R_AIL + 4.1 - A[-1][1]; A = [(x, z) if abs(x) > x0 or i < len(a) - 1 else (x, min(z + hb * max(0, (z - R_AIL + .5) / 4.), R_AIL + 4.1)) for i, (x, z) in enumerate(A)]; A += [(-x, z) for x, z in A[::-1]]; ri = R_AIL - 5; A += [(ri * math.sin(t), ri * math.cos(t)) for t in np.radians([D_AIL, D_AIL / 3, -D_AIL / 3, -D_AIL])]; C = np.array(A); C = C if aire(C) > 0 else C[::-1]; h = 7.85
    p = pile(C, [(.45, -h), (0, -h + .45), (0, h - .45), (.45, h)] if N == 0 else [(.45, -h), (.13, -h + .13), (0, -h + .45), (0, h - .45), (.13, h - .13), (.45, h)], "gris_bascule", haut=False); L = rentre(C, .45)
    for sg in (-1, 1): p = p + region(L, [], lambda b, z=sg * h: np.c_[b, np.full(len(b), z)], "gris_bascule", (0, 0, sg))
    return p                                         # plan (X, Y), extrusion suivant Z
def m_ailerons(): o = app(M_PONT, np.array([[AIL[0], AIL[1], Z_AIL - R_AIL]]))[0]; return cadre(o, EU, EN, -EV)


def m_plume(z=0.): return cadre(app(M_AVANT, np.array([[GND[0], GND[1], z]]))[0], M_AVANT[:3, 0] * MM, M_AVANT[:3, 1] * MM, M_AVANT[:3, 2] * MM)
V_BP = 22.3 - GND[1]                                  # centre du poussoir, sous le centre du boitier
def plume_cadre(N):
    """encadrement fixe du poussoir"""
    k = 2 if N == 0 else 6; e, i = rect(22.0, 24.6, 1.2, k), rect(18.7, 16.7, .8, k) + [0, V_BP]; G = [leve(e, -4.6), leve(e, .5), leve(rentre(e, .3), .8), leve(rentre(i, -.3), .8), leve(i, .5), leve(i, -4.6)]; p = grille(np.array(G), "noir_satin", fj=True); f = p.f[0]; q = np.cross(p.v[f[1]] - p.v[f[0]], p.v[f[2]] - p.v[f[0]]); g = p.v[list(f)].mean(0); return p if q[:2] @ g[:2] > 0 else p.retourne()
def plume_bouton(N): k = 2 if N == 0 else 6; return pile(rect(18.0, 16.0, .8, k) + [0, V_BP], [(0, -4.0), (0, -.75), (.55, -.2)] if N == 0 else [(0, -4.0), (0, -.8), (.06, -.62), (.45, -.25), (.62, -.2)], "bouton_gris", fin_haut="bouton_gris")
V_CH, Z_CH = 34.6 - GND[1], 2.6
def plume_garde(N):
    """garde transparente a croisillon ; repere sur la charniere : X a droite, Y le long du pan (vers le haut), Z sort"""
    k = 2 if N == 0 else 6; l, h = 23.0, 22.9; cy = 22.15 - 34.6; z0, z1 = 1.2 - Z_CH, 5.2 - Z_CH; e = rect(l, h, 1.5, k); i = rect(l - 2.8, h - 2.8, .6, k); T = lambda C, z: np.c_[C[:, 0], C[:, 1] + cy, np.full(len(C), z)]; G = [T(rentre(e, .3), z0), T(e, z0 + .3), T(e, z1 - .5), T(rentre(e, .5), z1), T(rentre(i, -.3), z1), T(i, z1 - .3), T(i, z0), T(rentre(e, .3), z0)]; p = grille(np.array(G), "noir_satin", fj=True, loin=None); f = p.f[len(e)]; q = np.cross(p.v[f[1]] - p.v[f[0]], p.v[f[2]] - p.v[f[0]]); g = p.v[list(f)].mean(0) - [0, cy, 0]; p = p if q[:2] @ g[:2] > 0 else p.retourne(); out = [p]; a = l / 2 - 1.15; b = h / 2 - 1.15
    for L, cx, cyy in ((np.array([(-.4, -b), (.4, -b), (.4, b), (-.4, b)]), 0, cy), (np.array([(-a, -.4), (-.25, -.4), (-.25, .4), (-a, .4)]), 0, cy + .95), (np.array([(.25, -.4), (a, -.4), (a, .4), (.25, .4)]), 0, cy + .95)): q = pile(L, [(0, z1 - 1.5), (0, z1 - .35), (.15, z1 - .2)], "noir_satin"); q.v[:, 1] += cyy; out.append(q)
    n_ = 6 if N == 0 else 20; a_ = np.linspace(-np.pi / 2, np.pi / 2, n_ + 1); jo = np.vstack([np.c_[1.6 * np.cos(a_), 1.6 * np.sin(a_)], [[-1.7, z1 - .2], [-1.7, z0 + .2]]]); M = np.eye(4); M[:3, :3] = [[0, 0, 1], [1, 0, 0], [0, 1, 0]]                       # joues de charniere : profil (Y, Z) tire suivant X
    for sg in (-1, 1): q = pile(jo, [(.2, 9.95), (0, 10.15), (0, 11.15), (.2, 11.35)], "noir_satin", bas=True); q = q.T(M); q = q if sg > 0 else q.T(np.diag([-1., 1., 1., 1.])); out.append(q)
    x = np.linspace(-9.97, 9.97, 2 if N == 0 else 420)                                    # axe et ressort a spires (photo B)
    out.append(tube(np.c_[x, 0 * x, 0 * x], 1.2 if N == 0 else np.where(np.abs(x) < 8.6, 1.28 - .38 * np.abs(np.sin(np.pi * x / .92)) ** 1.6, .8), 10 if N == 0 else 32, "noir_satin", bouts=(False, False))); return somme(out), T(rentre(i, .02), z1 - 1.62), 0
def m_garde(): return cadre(app(M_AVANT, np.array([[GND[0], GND[1] + V_CH, Z_CH]]))[0], M_AVANT[:3, 0] * MM, M_AVANT[:3, 1] * MM, M_AVANT[:3, 2] * MM)


def selecteur(N):
    """bouton noir brillant a deux creux et barrette centrale ; repere au centre de la bague, Z vers l'arriere, repere blanc en haut (Y+)"""
    n = 72 if N == 0 else 240; R = R_BOUTON; zr = 4.2; p = tour([(R, -9.6), (R, zr - .9), (R - .3, zr - .3), (R - .9, zr)] if N == 0 else [(R, -9.6)] + [(R - .9 + .9 * math.cos(a), zr - .9 + .9 * math.sin(a)) for a in np.linspace(0, np.pi / 2, 9)], n, "noir_brillant", haut=False); out = [p]
    hb, ri = 5.2, R - 3.2; m = 18 if N == 0 else 90; a0 = math.asin((hb + 2.2) / ri); trous = []
    for sg in (1, -1):                               # contour d'une demi-lune : corde a |X| = hb, arc de rayon ri
        t = np.linspace(-np.pi / 2 + a0, np.pi / 2 - a0, m + 1); A = np.c_[ri * np.cos(t), ri * np.sin(t)]; y1 = A[-1, 1]; co = np.array([(hb + 1.0, y1 + .45), (hb + .25, y1 + .1), (hb, y1 - .9)]); k = 10 if N == 0 else 50; ch = np.c_[np.full(k + 1, hb), np.linspace(y1 - .9, -(y1 - .9), k + 1)]; C = np.vstack([A, co[:2], ch, (co[:2] * [1, -1])[::-1]]); C[:, 0] *= sg; C = C if aire(C) > 0 else C[::-1]; g = np.array([sg * 19., 0.]); trous.append(C); cu = lambda x: (1 - .82 * x ** 1.6, zr - 10.9 * math.sin(np.pi / 2 * x) ** .9); lam = [(1.03 - .03 * math.sin(b), zr - .55 * (1 - math.cos(b))) for b in np.linspace(0, np.pi / 2, 4 if N == 0 else 7)] + [cu(x) for x in ((.12, .24, .4, .58, .78, 1.) if N == 0 else np.linspace(.05, 1, 34))]; trous[-1] = g + (C - g) * 1.03
        G = np.array([np.c_[g + (C - g) * l, np.full(len(C), z)] for l, z in lam]); out.append(grille(G, "noir_brillant", vers=(0, 0, 1), fj=True)); out.append(disque(G[-1], "noir_brillant", (0, 0, 1)))
    c = cercle(R - .9, n); out.append(region(c, trous, lambda q: np.c_[q, np.full(len(q), zr)], "noir_brillant", (0, 0, 1), pas=6. if N == 0 else 2.5)); mk = coins([(-3.2, 28.8), (3.2, 28.8), (3.2, 38.6), (-3.2, 38.6)], [1.6, 1.6, .8, .8], 2 if N == 0 else 8); out.append(pile(mk, [(0, zr - .02), (0, zr + .12), (.12, zr + .22)], "blanc_poussoir")); return somme(out)
def m_selecteur(): return M_FACE


# ------------------------------------------------------------------ secours du train, au plancher (figure 7.5.2, photo 13a)
from fixes import M_SOL, SOL_L, SOL_H, CONT_SOL
def sol(x, y, z=0.): return M_SOL @ tra(x, y, z)
def trappe_sol(N):
    """panneau de moquette, affleurant"""
    k = 1 if N == 0 else 5; c = rect(2 * SOL_L - 1.6, 2 * SOL_H - 1.6, .8, k); c = dens(c, 34. if N == 0 else 4.); return pile(c, [(0, -4.6), (0, -.7), (.7, 0)] if N == 0 else [(0, -4.6), (0, -.7), (.09, -.35), (.3, -.1), (.7, 0)], "moquette_commune", haut=False) + region(rentre(c, .7), [], lambda q: np.c_[q, np.zeros(len(q))], "moquette_commune", (0, 0, 1), pas=30. if N == 0 else 4.) + disque(leve(c, -4.6), "tole_verte", (0, 0, -1))
Y_SG = ((-116.95 + 120.95) * MM, (-121.7 + 120.95) * MM); X_SG = -(-1.35) * MM            # sangle : avant, arriere, milieu
def sangle(N):
    """sangle noire a etiquette, boucle relevee a l'arriere ; repere au plancher, origine a l'avant de la sangle"""
    l = 20.3; L = Y_SG[0] - Y_SG[1]; e = 1.5; k = 1 if N == 0 else 5; y = [0, -.8, -L * .33, -L * .66, -L + 26, -L + 16, -L + 8, -L + 2.5, -L] if N == 0 else np.r_[0, -.3, -.8, np.linspace(-6, -L + 26, 18), np.linspace(-L + 24, -L, 14)]; h = [.25, e, e, e, e + .2, e + 2.2, e + 5.0, e + 5.4, e + 3.0] if N == 0 else [.25, 1.1, e] + [e] * 18 + [e + 5.4 * math.sin(np.pi / 2 * min(1, t * 1.15)) ** 1.6 * (1 if t < .86 else math.sqrt(max(0, 1 - ((t - .86) / .15) ** 2)) * .55 + .45) for t in np.linspace(.03, 1, 14)]
    X = np.array([-l, -l + .5, -l * .5, 0, l * .5, l - .5, l]) if N == 0 else np.r_[-l, -l + .12, -l + .5, np.linspace(-l + 1.5, l - 1.5, 26), l - .5, l - .12, l]; b = np.where(np.abs(np.abs(X) - l) < 1e-6, -.55, np.where(np.abs(np.abs(X) - l) < .2, -.2, 0.)); G = np.array([[(x, yy, z + d * min(1, z / 1.2)) for x, d in zip(X, b)] for yy, z in zip(y, h)]); out = [grille(G, "sangle", vers=(0, 0, 1))]; bas_ = np.array([[(x, yy, .12 if i < 5 or N else z - 1.6) for x in (-l, l)] for i, (yy, z) in enumerate(zip(y, h))])
    if N == 0: bas_ = np.array([[(x, yy, z) for x in (-l, l)] for yy, z in zip(y, [.05, .05, .05, .05, .1, .4, 2.6, 3.0, 2.2])])
    else: bas_ = np.array([[(x, yy, max(.05, z - 1.6 if z > 2 else .05)) for x in (-l, l)] for yy, z in zip(y, h)])
    out.append(grille(bas_, "sangle", vers=(0, 0, -1)))
    for j, jb, s_ in ((0, 0, -1), (-1, -1, 1)): out.append(grille(np.stack([G[:, j], bas_[:, jb]]), "sangle", vers=(s_, 0, 0)))
    bt = lambda i: np.c_[G[i][:, 0], G[i][:, 1], np.full(len(G[i]), bas_[i][0, 2])]; out.append(grille(np.stack([G[-1], bt(-1)]), "sangle", vers=(0, -1, 0))); out.append(grille(np.stack([G[0], bt(0)]), "sangle", vers=(0, 1, 0)))
    la, Lb = 1.2 * MM / 2, (120.6 - 117.2) * MM; y0 = -(117.2 - 116.95) * MM; et = coins([(-la, y0 - Lb + 11.), (-la + 11., y0 - Lb), (la, y0 - Lb), (la, y0), (-la, y0)], 1.8, 2 if N == 0 else 6); et = dens(et, 40. if N == 0 else 4.); out.append(pile(et, [(0, e + .03), (0, e + .25), (.15, e + .35)], "etiquette_blanche")); return somme(out)
def etrier(N):
    """selecteur de derivation : bouton rond sur sa tige, corps six pans fixe"""
    n = 28 if N == 0 else 96; return tour([(4.2, -52), (4.2, -1.), (13.2, -1.), (14.0, -.2), (14.0, 9.6), (13.0, 10.6), (5.4, 10.6), (5.0, 11.0), (5.0, 17.4), (4.4, 18.0)] if N == 0 else [(4.2, -52), (4.2, -1.), (13.2, -1.), (13.7, -.8), (14.0, -.2), (14.0, 9.6), (13.7, 10.3), (13.0, 10.6), (5.6, 10.6), (5.15, 10.75), (5.0, 11.2), (5.0, 17.4), (4.85, 17.8), (4.4, 18.0)], n, "rouge_vif")
def pompe(N):
    """poignee de la pompe a main : tube couche vers l'arriere, axe en bas a l'avant ; X droite, Y vers l'arriere, Z haut"""
    n = 22 if N == 0 else 56; C = [(0, y, 17. * (3 * (min(y, 85) / 85) ** 2 - 2 * (min(y, 85) / 85) ** 3)) for y in ((0, 14, 28, 42, 56, 70, 85, 196) if N == 0 else np.linspace(0, 196, 60))]; p = tube(C, 9.0, n, "alu_satine", bouts=(True, False)); q = tour([(9.0, 0), (11.6, .8), (12.4, 1.6), (12.4, 92.), (11.4, 93.4), (4, 93.8)] if N == 0 else [(9.0, 0), (11.6, .3), (12.2, .8), (12.4, 1.6)] + [(12.4 - .5 * (i % 4 in (1, 2)), 6 + i * 1.6) for i in range(52)] + [(12.4, 92.), (12.1, 92.9), (11.4, 93.4), (4, 93.8)], n, "caoutchouc"); M = np.eye(4); M[:3, :3] = [[1, 0, 0], [0, 0, 1], [0, -1, 0]]; M[:3, 3] = (0, 110, 17.); return p + q.T(M)
P_DER, P_POMPE = (-30., 92., -42.), (2., 95., -52.)                                         # places dans le puits (repere du trou)
def fixe_sol(N):
    """corps de la pompe et du selecteur, au fond du puits"""
    n = 24 if N == 0 else 72; a = tour([(11., -95.), (11., -72.), (9.6, -70.6), (5.6, -70.6), (5.6, -76.)], 6, "laiton", haut=False).T(tra(P_DER[0], P_DER[1])); c = tour([(17., -95.), (17., -68.), (15.8, -66.8), (.01, -66.8)], n, "alu_satine").T(tra(P_POMPE[0], P_POMPE[1])); out = [a, c]
    for sg in (-1, 1): L = np.array([(-9., -67.5), (9., -67.5), (9., -52.), (4.5, -44.5), (-4.5, -44.5), (-9., -52.)]); q = pile(L, [(.4, 0), (0, .4), (0, 3.6), (.4, 4.)], "alu_satine", bas=True); M = np.eye(4); M[:3, :3] = [[0, 0, 1.], [1, 0, 0], [0, 1, 0]]; M[:3, 3] = (P_POMPE[0] + (9.8 if sg > 0 else -13.8), P_POMPE[1], 0); out.append(q.T(M))
    return somme(out)


def plume_lum(N):
    """mot ON, ambre, dans le poussoir : cellule de l'atlas des voyants, coordonnees 0..1"""
    l, h = 9.6, 5.4; p = Piece(); return p.ajoute([(-l / 2, V_BP - h / 2, .02), (l / 2, V_BP - h / 2, .02), (l / 2, V_BP + h / 2, .02), (-l / 2, V_BP + h / 2, .02)], [(0, 1, 2, 3)], [[(0, 0), (1, 0), (1, 1), (0, 1)]], "CKP_VOYANTS")
def plume_vitre(N): return disque(plume_garde(N)[1], "CKP_VERRE", (0, 0, 1))


def toutes(N):
    from forme import raz
    L = m_levier(TH_IDLE); raz(); pom, (c0, nt, e1, e2), Mb = pommeau(N); r = {"CON_001": (pom + tige(N) + (points_couture() if N == 1 else Piece()), L, None)}
    def a(k, f, M, par=None): raz(); x = f(N); r[k] = (x, M, par)
    a("CON_001_TOILE", sillon, L); a("CON_002", gachette, L, "CON_001"); a("CON_003", bouton_rond, L @ np.vstack([np.c_[np.stack([e1, e2, nt], 1), c0], [0, 0, 0, 1]]), "CON_001"); a("CON_004", bouton_at, L @ Mb, "CON_001"); a("CON_005", volets, m_volets() @ rot("X", ANG_V["UP"])); a("CON_006", volant, m_volant()); a("CON_007", ailerons, m_ailerons()); a("CON_008", plume_bouton, m_plume()); a("CON_009", lambda n: plume_garde(n)[0], m_garde()); a("CON_010", selecteur, m_selecteur() @ rot("Z", 57.)); a("CONSOLE_PLUME", plume_cadre, m_plume())
    if N == 0: a("CON_008_LUM", plume_lum, m_plume(), "CON_008"); a("CON_009_VERRE", plume_vitre, m_garde(), "CON_009")
    a("SOL_001", lambda n: trappe_sol(n).T(tra(0, .8 - SOL_H, 0)), sol(0, SOL_H - .8));                                  # origine sur l'arete autour de laquelle elle se leve
    a("SOL_002", sangle, sol(X_SG, Y_SG[0]), "SOL_001"); a("SOL_003", etrier, sol(*P_DER)); a("SOL_004", pompe, sol(*P_POMPE) @ np.diag([-1., -1., 1., 1.])); a("CONSOLE_POMPE", fixe_sol, M_SOL); return r
if __name__ == "__main__":
    import time
    for N in (0, 1):
        t = time.time(); T_ = 0
        for k, (p, M, _) in toutes(N).items(): n = sum(len(f) - 2 for f in p.f); T_ += n; print(N, k, len(p.v), "sommets", n, "triangles", app(M, p.v).min(0).round(2), app(M, p.v).max(0).round(2))
        print("total", T_, "%.1f s" % (time.time() - t))
