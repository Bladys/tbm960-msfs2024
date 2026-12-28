# -*- coding: utf-8 -*-
"""Garniture basse de la porte pilote refaite le 28/12/2026 d'apres les photos de l'utilisateur (vrai 960) : retours_copie8/porte/JOURNAL.md.
Cotes relevees sur deux photos calees sur notre porte (cale3.py, cale964.py) ; pouces H (x gauche, y haut, a vers le nez), longueurs en mm la ou c'est ecrit.
  vide-poche : bord avant en S a levre ronde, cavite qui passe derriere le panneau et derriere l'accoudoir
  accoudoir  : dessus incline, rouleau pique, filet, joue plate a bord bas en arche, fente a son bout arriere
  ilot       : plage de la bouche d'air au bord en S ; bouche a bague plate grise et buse noire ; platine en parallelogramme"""
import math
import numpy as np
import peau as K
import pieces6_porte as PP
from peau import Courbe, Maille

IN = 25.4; BAS, MOULE, NOIR = PP.BAS, PP.MOULE, "noir_mat"; _pch, _s, _n, _smax, _smin = PP._pch, PP._s, PP._n, PP._smax, PP._smin
YT = [(-142.6, 2.86), (-141.6, 2.94), (-140.6, 3.10), (-139.0, 3.36), (-137.7, 3.58), (-136, 3.84), (-134.2, 4.13), (-132.3, 4.49), (-130.9, 4.80), (-129.6, 4.94), (-128.4, 4.93), (-127.2, 4.72), (-126.1, 4.34), (-125.0, 3.88), (-124.1, 3.58), (-123.2, 3.41), (-122.3, 3.36), (-121.3, 3.40), (-120.3, 3.52), (-119.2, 3.70), (-118.0, 3.92), (-116.8, 4.12), (-115.0, 4.4)]          # arete haute (a, y)
YB = [(-142.6, 2.08), (-140.2, 2.08), (-139.6, 2.10), (-138.2, 2.20), (-134.9, 2.50), (-133.0, 2.72), (-131.4, 2.92), (-130.3, 2.96), (-129.4, 2.82), (-128.6, 2.48), (-127.7, 1.92), (-126.9, 1.46), (-126.1, 1.16), (-125.2, 1.05), (-124.2, 1.06), (-122.1, 1.13), (-119.9, 1.32), (-118, 1.5), (-116.0, 1.65)]          # bord bas de la joue : l'arche au-dessus du vide-poche
EA = [(-142.6, -16), (-141.9, -9), (-141.3, 0), (-140.7, 11), (-140.1, 20), (-139.4, 24.5), (-138, 27.5), (-135, 30), (-130, 31), (-120.4, 31), (-119.2, 30), (-118.2, 26), (-117.4, 17), (-116.8, 5), (-116.2, -9), (-115.4, -20)]          # saillie de l'arete devant S (mm)
TX = [(-142.6, .20), (-139, .16), (-134, .10), (-128.5, .10), (-126.3, .17), (-124.6, .31), (-123.3, .42), (-121, .46), (-118, .46), (-115, .46)]          # pente du dessus, vers le mur
POCHE = [(-139.45, 2.45), (-139.28, 1.55), (-138.78, .55), (-138.12, -.75), (-137.55, -1.60), (-136.85, -2.25), (-135.9, -2.74), (-134.85, -2.96), (-133.88, -2.86), (-133.2, -2.50), (-132.68, -1.90), (-132.25, -1.30), (-131.75, -.85), (-131.1, -.62), (-130.3, -.55), (-128.4, -.45), (-126.75, -.36), (-126.2, -.14), (-126.05, .40), (-126.05, 1.15), (-126.35, 2.0), (-127.6, 2.85), (-129.4, 3.55), (-131.8, 3.45), (-135.8, 3.05), (-138.4, 2.95)]          # ouverture (a, y), relevee au ras du panneau
CAVE = [(-139.75, 2.6), (-139.5, 1.2), (-138.95, .1), (-138.3, -1.2), (-137.5, -2.3), (-136.4, -3.15), (-134.6, -3.55), (-131.5, -3.55), (-128.4, -3.4), (-126.5, -2.7), (-125.75, -1.3), (-125.7, .4), (-125.75, 1.5), (-126.5, 2.6), (-128.4, 3.6), (-131, 3.9), (-135.5, 3.5), (-138.6, 3.2)]          # la cavite, plus grande que l'ouverture devant et dessous
LEVRE = 4.6                                                                           # rayon de la levre du vide-poche (mm)
PROF = 50.0                                                                           # profondeur du vide-poche (mm)
ILOT = [(-125.6, 3.50), (-124.4, 3.86), (-123.3, 4.02), (-122.35, 4.18), (-121.6, 4.55), (-121.05, 5.15), (-120.72, 5.85), (-120.38, 6.45), (-119.85, 6.90), (-119.1, 7.25), (-118.2, 7.75), (-117.4, 8.5), (-115.0, 9.4), (-113.0, 7.0), (-113.0, 2.6), (-119.0, 2.2), (-125.0, 2.6)]          # bord en S, ferme loin devant et sous l'accoudoir
MARCHE, L_MARCHE = 8.0, 6.5                                                           # hauteur et largeur du bord de l'ilot (mm)
R1, R2 = .30, .11                                                                     # rouleau de l'arete, bord bas de la joue
FENTE_A = -139.80                                                                     # fente entre la joue et le retour de garniture
TIR = dict(L=2.52, H=.80, k=.78, a=-122.45, x=22.02)                                    # platine de la tirette : longueur, largeur, biais, place
_M = {}


def _courbe(T, sigma=.06): return K.boucle([K.flanc(np.array([y]), np.array([a]), 1)[0] for a, y in T], sigma)
def memo(k, f):
    if k not in _M: _M[k] = f()
    return _M[k]
def ouverture(): return memo("po", lambda: _courbe(POCHE).decale(LEVRE * .75))
def cave(): return memo("ca", lambda: _courbe(CAVE))
def ilot(): return memo("il", lambda: _courbe(ILOT))


# ------------------------------------------------------------------ dessus de l'accoudoir
def x_arete(a):
    """abscisse de l'arete : S au niveau de l'arete moins la saillie"""
    a = np.asarray(a, float); q = K.flanc(_pch(a, YT) - .4, a, 1); return K.point(q)[:, 0] - _pch(a, EA) / IN


_AX = np.linspace(-143, -114.5, 286)
def _xe(a): return np.interp(a, _AX, memo("xe", lambda: x_arete(_AX)))
def y_dessus(x, a): a = np.asarray(a, float); return _pch(a, YT) + _pch(a, TX) * np.clip(np.asarray(x, float) - _xe(a) - R1, -.3, 4)


# ------------------------------------------------------------------ relief du panneau
def relief(q):
    q = K._q(q); Cb, nb, _ = PP.BUSE[1]; nb = _n(nb); P = K.point(q); y, a = P[:, 1], P[:, 2]; d = -K.C("porte_pilote").proche(q)[1]; dc = (K._y_ceinture(a) - y) * IN; xf = _pch(a, PP.XF)
    yl = y_dessus(xf, a); garde = _s(y, _pch(a, YB) + .45, _pch(a, YB) + 1.0)
    b = PP.e_x(q, xf, 1) * _s(dc, 4, np.interp(a, [-128, -121], [58, 38])) * _s(d, 12, 66) * _s(y, _pch(a, YB) + .55, _pch(a, YT) - .30)
    st = _s(-ilot().proche(q)[1], 0, L_MARCHE) * garde
    h = _smin(PP.e_plan(q, Cb, nb), np.interp(y, [3.8, 4.9], [24.0, 41.0]), 16.0); w = _s(a, Cb[2] + 3.1, Cb[2] + .75) * _s(np.maximum(y - Cb[1], 0), 2.35, 1.12)
    m = _s(dc, 6, 26) * _s(d, 6, 22); u = b + MARCHE * m; u = u + w * (_smax(u, h, 9.0) - u)
    r = b + st * (u - b)
    t = np.clip((y - yl) / .46, 0, 1); T = np.clip((y - yl) / .85, 0, 1); bas = _s(d, 6, 26) * garde
    return r + bas * ((1 - st) * 7.0 * (1 - t) ** 2 + st * 17.0 * (1 - T) ** 2.4)


def fin(q):
    """echelle des mailles : 1 partout, plus petite pres du bord en S, du pied de l'accoudoir"""
    P = K.point(q); y, a = P[:, 1], P[:, 2]; s = np.abs(ilot().proche(q)[1] + L_MARCHE / 2); k = (y > _pch(a, YT) - .1); f = np.where((s < L_MARCHE) & k & (y < 8.2), .33, 1.0); yl = y_dessus(_pch(a, PP.XF), a); return np.where((y > yl - .1) & (y < yl + .5), np.minimum(f, .6), f)


def cache(q): P = K.point(q); y, a = P[:, 1], P[:, 2]; return (a > -139.3) & (a < -118.6) & (y > _pch(a, YB) + .18) & (y < _pch(a, YT) - .45)


def garniture_bas():
    cr = PP.creneau(); R = K.C("porte_pilote").decale(-(K.JEU_PORTE - 1.5) / 2); q_ = PP._vers_q
    ext = K.contour([(R, q_(-3, -139.9)), "ceinture_g", (R, q_(5, -115.75)), cr], q_(6, -130), 1.5, [PP.COINS, PP.COINS, 5.0, 5.0])
    po = ouverture(); g = PP.trou_buse(1); V = PP.places_voyants()[3:]; vo = [PP.cercle_S(q, r) for q, r in V]
    m = PP.panneau_(ext, [po, g[0]] + vo, pas_mm=30, pas_trous=[9, 8, 5], maille_mm=(11., 34.), relief=relief, cache=cache, grille=PP.grille_bas(1), tol_mm=.5, tol_deg=11.0, fin=fin).etiquette(BAS)
    return m + vide_poche() + PP.niche(cr) + PP.fond_buse(g, relief) + PP.voyants(V, relief)[0]


def vide_poche():
    """levre ronde qui rentre dans l'ouverture, puis cavite plus large, sombre, a fond arrondi"""
    r = LEVRE; w = np.radians(np.linspace(0, 90, 7)); pr = [(-r * math.sin(x), -r * (1 - math.cos(x))) for x in w] + [(-r + .1, -r - 3.5), (-r + 1.2, -r - 6.5)]
    m = PP.tour(ouverture(), pr, BAS, relief, pas_mm=9, tangent=True)
    c = cave(); rf = 14.0; z = -PROF; pc = [(0, -5.5), (-.6, -16), (-1.6, z + rf)] + [(-1.6 - rf * (1 - math.cos(x)), z + rf - rf * math.sin(x)) for x in np.radians([18, 36, 54, 72, 90])]
    k = PP.tour(c, pc, MOULE, None, pas_mm=14); n = len(PP.stations_(c, 14)); a = len(pc) * (n + 1); N = K._pose(c.a(PP.stations_(c, 14)), 0.0, None)[1]; k.N[a - n - 1:a] = np.r_[N, N[:1]]
    return m + k + PP.fond(k.V[a - n - 1:a - 1], MOULE, None, z, N)


# ------------------------------------------------------------------ accoudoir
def pied(A):
    """ou le dessus de l'accoudoir rencontre le panneau : abscisse x pour chaque station a"""
    Y = np.linspace(-.6, 1.1, 60); Q = np.concatenate([K.flanc(_pch(A, YT) + y, A, 1) for y in Y]); P = K._pose(Q, 0.0, relief)[0].reshape(len(Y), len(A), 3); G = P[..., 1] - y_dessus(P[..., 0].ravel(), P[..., 2].ravel()).reshape(P.shape[:2]); o = np.zeros((len(A), 2))
    for i in range(len(A)):
        k = np.flatnonzero((G[:-1, i] < 0) & (G[1:, i] >= 0)); k = k[-1] if len(k) else 0; f = np.clip(-G[k, i] / (G[k + 1, i] - G[k, i] + 1e-12), 0, 1); X = P[k, i] + f * (P[k + 1, i] - P[k, i]); o[i] = X[0], X[2]
    return o


def accoudoir():
    """(maille, points de la nappe principale, rang de la piqure)"""
    a0, a1 = TIR["a"] - TIR["L"] / 2 + .16, TIR["a"] + TIR["L"] / 2 - .16; f0 = FENTE_A
    A = np.unique(np.r_[np.linspace(-141.7, -116.25, 66), a0, a1, f0 - .062, f0 - .045, f0 + .045, f0 + .062]); A = A[np.r_[True, np.diff(A) > .012]]; spe = np.isin(A, [a0, a1, f0 - .062, f0 - .045, f0 + .045, f0 + .062]); pr = np.array([(np.abs(A[spe] - x).min() < .11) for x in A]); A = A[spe | ~pr]
    xe = _xe(A); yt = _pch(A, YT); yb = _pch(A, YB); xs = K.point(K.flanc(yt - .4, A, 1))[:, 0]; xp = pied(A)[:, 0]; xw = np.minimum(xp + .22, _pch(A, PP.XF) + .3); hx = TIR["H"] / 2 - .13; ma, mb = TIR["x"] - hx, TIR["x"] + hx; fi = xe + R1
    dans = (A > a0 - 2.2) & (A < a1 + 2.2); ha = np.where(dans, np.maximum(ma, fi + .03), fi + (xw - fi) * .33); hb = np.where(dans, np.maximum(mb, ha + .1), fi + (xw - fi) * .66)
    v = np.where((A < a0 - .001), _s(A, a0 - 2.2, a0), np.where(A > a1 + .001, _s(A, a1 + 2.2, a1), 1.0)); R = []
    for x in (xw, (xw + hb) / 2, hb, (ha + hb) / 2, ha, (ha + fi) / 2): sh = np.clip(np.abs(x - TIR["x"]) , 0, hx) * np.sign(x - TIR["x"]); u = np.where(x > mb + .02, np.exp(-((x - mb) / .35) ** 2), 1.0); g = A - TIR["k"] * sh * v * u; R.append(np.stack([x, y_dessus(x, g), g], 1))
    y0 = y_dessus(fi, A); yc, xc = y0 - R1, xe + R1; p = np.arctan(_pch(A, TX)); W = [90, 74, 58, 42, 26, 10, -6, -20]
    for w in W: t = np.radians(w) + p * _s(w, 40, 90); R.append(np.stack([xc - R1 * np.cos(t), yc + R1 * np.sin(t), A], 1))
    e = np.radians(-20); xg, yg = xc - R1 * math.cos(e), yc + R1 * math.sin(e); xj = xe + .055          # filet sous le rouleau, puis la joue plate
    R += [np.stack([xg + .052, yg - .020, A], 1), np.stack([xg + .058, yg - .045, A], 1), np.stack([xj + .012, yg - .070, A], 1), np.stack([xj, yg - .095, A], 1)]; h = (yg - .095) - (yb + R2); xk = xj + .10 * np.clip(h, 0, 2) / 2; h = np.maximum(h, .02)
    for f in (.3, .65, 1): R.append(np.stack([xj + (xk - xj) * f - .012 * math.sin(math.pi * f), yg - .095 - h * f, A], 1))
    for w in np.radians([30, 60, 90]): R.append(np.stack([xk + R2 - R2 * np.cos(w), yg - .095 - h - R2 * np.sin(w), A], 1))
    yy = yg - .095 - h - R2; xd = np.maximum(xs + .30, xk + R2 + .1); R += [np.stack([(xk + R2 + xd) / 2, yy + .01, A], 1), np.stack([xd, yy + .02, A], 1)]; P = np.stack(R)
    n0 = 6 + 3; jf = np.flatnonzero(np.abs(A - f0) < .05); prof = np.r_[np.zeros(n0), .5, np.ones(len(P) - n0 - 1)][:, None]; P[:, jf, 0] += .30 * prof          # la fente : la joue s'ouvre de 2,3 mm sur 7,6 mm de fond
    m = PP.nappe(P, BAS, np.array([-.8, .6, 0.])); k = len(A); i0, i1 = int(np.argmin(abs(A - a0))), int(np.argmin(abs(A - a1))); j = np.array([r * k + i for r in (2, 3) for i in range(i0, i1)]); s = np.isin(m.F.min(1), j); assert s.sum() == len(j), (s.sum(), len(j)); g = ~s
    jn = np.array([r * k + jf[0] for r in range(n0 + 1, len(P) - 1)]); no = np.isin(m.F.min(1), jn); m = m._extrait(g & ~no) + m._extrait(no).etiquette(NOIR); return K.detend(m), P, A


def couture(P, A, r=8):
    """piqure sur l'epaule du rouleau, du bout arriere au bout avant"""
    X = P[r]; N = _n(np.cross(np.gradient(X, axis=0), P[r + 1] - P[r - 1])); N = N * np.sign(N @ [-.7, .7, 0])[:, None]; g = (A > -141.0) & (A < -117.2) & (np.abs(A - FENTE_A) > .05); return X[g], N[g]


def trait_pied(L=1.5):
    """fin trait sombre entre le panneau et le dessus de l'accoudoir, qui finit la ou l'ilot commence"""
    A = np.linspace(-139.9, -123.9, 90); o = pied(A); x, a = o[:, 0], o[:, 1]; w = L / IN * np.minimum(1, np.minimum(_s(A, -139.95, -138.9), _s(A, -123.85, -124.9)) + .12); P = np.stack([np.stack([x + .02, y_dessus(x + .02, a) + .012, a], 1), np.stack([x - w, y_dessus(x - w, a) + .012, a], 1)]); return PP.nappe(P, NOIR, np.array([0, 1.0, 0]))


def coupe_basse():
    """fin joint entre le retour de garniture et le panneau du vide-poche, du bord de la porte a la fente (y 2,08)"""
    a = np.linspace(-141.75, FENTE_A - .05, 14); q = K.flanc(np.full(len(a), 2.045), a, 1); q2 = K.flanc(np.full(len(a), 2.11), a, 1); return PP.nappe(np.stack([K._pose(q, .25, relief)[0], K._pose(q2, .25, relief)[0]]), NOIR, np.array([-1.0, 0, 0]))


# ------------------------------------------------------------------ platine de la tirette, bouche d'air
def repere_tirette():
    a, x = TIR["a"], TIR["x"]; h = .05; p = lambda x, a: np.array([x, float(y_dessus(np.array([x]), np.array([a]))[0]), a]); X = p(x + .106 * h, a + h) - p(x - .106 * h, a - h); D = p(x + h, a) - p(x - h, a); Z = _n(np.cross(X, D)); Z = Z * np.sign(Z[1]); X = _n(X); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = X, np.cross(Z, X), Z, p(x, a); return M


def tirette():
    """platine satinee en parallelogramme : cadre plat a bords ronds, fente noire cote paroi, barrette bombee cote siege"""
    import formes as X
    from geo import garde_sens; from pieces_fus_porte_pilote import coque
    M = repere_tirette(); L, H, k = TIR["L"], TIR["H"], TIR["k"]
    def bi(dl, dh, r, z, cy=0.0): q = np.array(X.rect(L - dl, H - dh, r, pas=20), float); return np.c_[q[:, 0] - k * q[:, 1], q[:, 1] + cy, np.full(len(q), z)]
    N_ = [bi(0, 0, .05, -.05), bi(0, 0, .05, .004), bi(.018, .018, .045, .018), bi(.060, .050, .040, .024), bi(.200, .180, .035, .022), bi(.225, .205, .035, .010), bi(.245, .225, .03, -.03), bi(.250, .230, .03, -.24)]
    p = X.lisse(coque(np.stack(N_, 1), "inox", ferme=True), 35); f = bi(.250, .230, .03, -.24); p.ajoute(f, [tuple(range(len(f)))[::-1]], [[(v[0], v[1]) for v in f][::-1]], NOIR)
    n = 9; W = np.linspace(-1, 1, n); l = L - .30; b = []          # barrette : dos rond, bouts qui plongent
    for w in W: y = -.110 + .165 * w; z = .000 - .105 * w * w; xx = np.linspace(-l / 2, l / 2, 25); b.append(np.c_[xx - k * y, np.full(25, y), z - .075 * np.clip((np.abs(xx) - l / 2 + .34) / .34, 0, 1) ** 2])
    p = p + X.lisse(coque(np.array(b), "chrome"), 50); return dict(p=garde_sens(X.lisse(p.T(M), 50)), nom="PP_TIRETTE", os_=PP.PP, atlas="P", densite=1.6, ouvert=1, eclate=(-17, 0, 0), ref="photo de l'utilisateur du 28/12 (p02)", libelle="Platine de métal satiné en parallélogramme, encastrée dans l'accoudoir devant la bouche d'air, avec sa tirette bombée")


def bouche_air():
    """bouche d'air orientable : bague plate gris fonce a trois vis, coupelle, boule noire et sa buse tournee vers le siege"""
    import formes as X, pieces_fus_porte_pilote as PO
    from geo import garde_sens, revolution, rot, somme, tra, tige
    RAD = math.pi / 180
    co = revolution([(-.012, 1.095), (.026, 1.090), (.046, 1.066), (.048, .850), (.036, .826)], 48, "gris_radiateur", seuil=40) + revolution([(.036, .826), (.018, .818), (-.10, .800), (-.10, .62)], 48, "plastique_noir", seuil=40)
    vis = somme([X.bloc(X.rect(.085, .085, .042, pas=6), .044, .056, .006, NOIR, bas=0).T(rot("Z", v) @ tra(.955, 0, 0)) for v in (35, 155, 275)])
    R_ = .775; a = [104, 88, 73, 60, 49]; bu = revolution([(R_ * math.sin((90 - v) * RAD) if 0 else R_ * math.cos(v * RAD), R_ * math.sin(v * RAD)) for v in a] + [(.555, .560), (.640, .548), (.905, .540), (.925, .528), (.925, .478), (.905, .464), (.55, .440), (.30, .425), (.30, 0)], 36, "plastique_noir", seuil=38)
    ai = X.bloc(X.rect(.86, .040, .0), .31, .70, .006, "plastique_noir", bas=0) + tige(.31, .72, .085, 14, "plastique_noir", .02)
    return dict(p=garde_sens(X.lisse((co + vis + (bu + ai).T(tra(0, 0, -.16) @ rot("X", 14) @ rot("Y", -16))).T(PO.M_NEZ), 45)), nom="PP_BOUCHE_AIR", os_=PP.PP, atlas="P", densite=1.5, ouvert=1, eclate=(-16, 0, 0), ref="photo de l'utilisateur du 28/12 (p02)", libelle="Bouche d'air orientable : bague plate grise, boule et buse noires")
