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
YB = [(-142.6, 1.25), (-140.0, 1.36), (-138.7, 1.55), (-137.2, 1.82), (-135.5, 2.08), (-133.9, 2.33), (-132.4, 2.55), (-131.2, 2.68), (-130.3, 2.68), (-129.4, 2.56), (-128.6, 2.30), (-127.7, 1.86), (-126.9, 1.46), (-126.1, 1.14), (-125.2, .98), (-124.2, .95), (-122.1, 1.05), (-119.9, 1.30), (-118, 1.5), (-116.0, 1.65)]          # bord bas de la joue : moyenne de F-HAHF et p14 (porte/releve_fh.py, 28/12), qui s'accordent a 2 mm
EA = [(-142.6, -1), (-139.8, 1), (-138.6, 6), (-137, 13.5), (-135, 22), (-133, 27.5), (-130, 31), (-120.4, 31), (-119.2, 30), (-118.2, 26), (-117.4, 17), (-116.8, 5), (-116.2, -9), (-115.4, -20)]          # saillie de l'arete devant S (mm) ; a l'arriere l'accoudoir s'arrete net contre la bande plate
TX = [(-142.6, .20), (-139, .16), (-134, .10), (-128.5, .10), (-126.3, .15), (-124.6, .25), (-123.3, .36), (-121, .44), (-118, .46), (-115, .46)]          # pente du dessus, vers le mur
POCHE = [(-139.52, 1.78), (-139.36, 1.20), (-138.95, .30), (-138.30, -.85), (-137.55, -1.75), (-136.75, -2.40), (-135.8, -2.84), (-134.75, -3.04), (-133.75, -2.92), (-133.05, -2.52), (-132.55, -1.90), (-132.12, -1.26), (-131.6, -.82), (-130.95, -.62), (-130.2, -.55), (-128.4, -.45), (-126.7, -.34), (-126.05, -.10), (-125.85, .40), (-125.90, 1.00), (-126.35, 1.46), (-127.3, 2.00), (-128.2, 2.58), (-129.2, 3.04), (-130.5, 3.24), (-132.5, 3.06), (-135.0, 2.70), (-137.5, 2.26), (-139.0, 2.00)]          # ouverture (a, y), relevee au ras du panneau : p14 et F-HAHF
CAVE = [(-139.78, 2.3), (-139.55, 1.1), (-139.1, .1), (-138.5, -1.1), (-137.7, -2.2), (-136.5, -3.15), (-134.6, -3.65), (-131.5, -3.6), (-128.4, -3.4), (-126.3, -2.7), (-125.55, -1.3), (-125.5, .4), (-125.6, 1.4), (-126.5, 2.3), (-128.4, 3.4), (-131, 3.7), (-135.5, 3.1), (-138.6, 2.6)]          # la cavite, plus grande que l'ouverture devant et dessous
LEVRE = 4.0                                                                           # rayon de la levre du vide-poche : bord moule a grand rayon (F-HAHF)
PROF = 50.0                                                                           # profondeur du vide-poche (mm)
A_J, A_B = -124.7, -120.9                                                              # ou le dessus passe de l'accoudoir a l'ilot ; ou la joue commence a tourner vers l'avant de la porte
BORD_S = [(-124.50, 4.20), (-123.9, 4.10), (-123.2, 4.05), (-122.4, 4.07), (-121.6, 4.18), (-121.0, 4.40), (-120.66, 4.72), (-120.40, 5.15)]          # bord de l'ilot contre le panneau (a, y), releve sur p14 le long du trace rouge de l'utilisateur
PLAGE = .27                                                                           # saillie de cette plage sur la paroi du creux (po)
R_BAGUE = 1.30                                                                        # l'ilot suit la bague de la bouche d'air a ce rayon (po)
R1, R2 = .30, .11                                                                     # rouleau de l'arete, bord bas de la joue
JOUR = .14                                                                            # jour noir entre la bande et le bout de l'accoudoir (po)
A0 = -139.90                                                                          # bout arriere de l'accoudoir, avant le cisaillement qui le met parallele a la bande
BANDE = [(-.6, -138.9), (.4, -139.2), (1.4, -139.5), (2.3, -139.8), (3.4, -140.35), (4.6, -140.85), (6.5, -141.45), (8.0, -141.85), (9.4, -142.2), (11.6, -142.95)]          # (y, a) : bord interieur de la bande plate arriere, F-HAHF et p14 a 2 mm pres
JONC = [(-145.5, 2.05), (-141.0, 2.05), (-139.85, 2.07), (-139.2, 2.33), (-137.5, 2.68), (-135.0, 3.12), (-132.5, 3.50), (-130.5, 3.66), (-129.0, 3.46), (-127.9, 2.92), (-127.0, 2.34), (-126.0, 1.84), (-125.0, 1.66), (-121.0, 1.62), (-118.5, 1.64), (-113.5, 1.66)]          # (a, y) : joint entre panneau du creux et panneau du bas ; visible seulement sur la bande arriere et au bord avant, comme sur les photos
NICHE_E, NICHE_B = 20.0, 7.0                                                          # renfoncement de l'echelle, MEME matiere : profondeur en haut (chapes a -11 mm), en bas
TIR = dict(L=2.42, H=.84, k=1.25, a=-121.62, x=22.13)                                    # platine de la tirette
_M = {}


def a_bande(y): return _pch(np.asarray(y, float), BANDE)
def y_jonc(a): return _pch(np.asarray(a, float), JONC)
def _rampe(x, a, b, r=.22):
    """pente droite de 0 a 1 entre a et b, coins ronds : un epaulement moule, sans le milieu raide de _s"""
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); h = 1 / (1 - r); return np.where(t < r, h * t * t / (2 * r), np.where(t > 1 - r, 1 - h * (1 - t) ** 2 / (2 * r), h * (t - r / 2)))
def _courbe(T, sigma=.06): return K.boucle([K.flanc(np.array([y]), np.array([a]), 1)[0] for a, y in T], sigma)
def memo(k, f):
    if k not in _M: _M[k] = f()
    return _M[k]
def ouverture(): return memo("po", lambda: _courbe(POCHE).decale(LEVRE * .75))
def cave(): return memo("ca", lambda: _courbe(CAVE))


# ------------------------------------------------------------------ dessus de l'accoudoir
def x_arete(a):
    """abscisse de l'arete : S au niveau de l'arete moins la saillie"""
    a = np.asarray(a, float); q = K.flanc(_pch(a, YT) - .4, a, 1); return K.point(q)[:, 0] - _pch(a, EA) / IN


_AX = np.linspace(-143, -114.5, 286)
def _xe(a): return np.interp(a, _AX, memo("xe", lambda: x_arete(_AX)))
def y_dessus(x, a): a = np.asarray(a, float); return _pch(a, YT) + _pch(a, TX) * np.clip(np.asarray(x, float) - _xe(a) - R1, -.3, 4)


# ------------------------------------------------------------------ ilot : reunion adoucie du dessus de l'accoudoir, d'une plage contre la paroi et du plan de la bouche d'air
def plage(a): return -.30 + (PLAGE + .30) * _s(a, -125.2, -122.3)                      # le bord en S nait dans la paroi, puis s'en degage tout doucement (N1253C, image 21 : aucun ressaut)
def _axes():
    def f(): C, n, _ = PP.BUSE[1]; n = _n(n); m = _n(n + np.array([-.40, .92, 0.0])); u = _n(np.array([0, 0, 1.0]) - m[2] * m); return C, n, m, u, np.cross(m, u)
    return memo("axes", f)


def champ(X):
    """distance approchee (po) devant la surface de l'ilot, + cote cabine"""
    C, n, *_ = _axes(); x, y, a = X[..., 0], X[..., 1], X[..., 2]; s = x.shape; T = _pch(a.ravel(), TX).reshape(s); d1 = (y - y_dessus(x.ravel(), a.ravel()).reshape(s)) / np.sqrt(1 + T * T); d3 = _pch(a.ravel(), PP.XF).reshape(s) - plage(a) - x; h = (X - C) @ n; ro = np.linalg.norm((X - C) - h[..., None] * n, axis=-1); w = _s(ro, 1.12, 1.62); return h * (1 - w) + _smin(_smin(d1, d3, .42), h, .85) * w


def surface(uv):
    """points et normales de l'ilot au-dessus des coordonnees (u, v) de son plan moyen"""
    C, n, m, u, v = _axes(); uv = np.asarray(uv, float); B0 = C + uv[:, :1] * u + uv[:, 1:] * v; lo, hi = np.full(len(uv), -5.0), np.full(len(uv), 5.0)
    for _ in range(34): t = (lo + hi) / 2; g = champ(B0 + t[:, None] * m) > 0; hi = np.where(g, t, hi); lo = np.where(g, lo, t)
    X = B0 + ((lo + hi) / 2)[:, None] * m; h = .01; G = np.stack([champ(X + h * e) - champ(X - h * e) for e in np.eye(3)], 1); return X, _n(G)
def uv_(X): C, n, m, u, v = _axes(); D = np.atleast_2d(X) - C; return np.stack([D @ u, D @ v], 1)
def sur_dessus(x, a): return np.stack([np.asarray(x, float), y_dessus(x, a), np.asarray(a, float)], 1)


def _lisse(P, n=600, s=5):
    """courbe ouverte lisse par des points, au pas constant ; bouts tenus"""
    P = np.asarray(P, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) ** .5)]; T = np.stack([PP._pch(np.linspace(0, d[-1], 4 * n), list(zip(d, P[:, k]))) for k in range(P.shape[1])], 1)
    for _ in range(2): l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(T, axis=0), axis=1))]; T = np.stack([np.interp(np.linspace(0, l[-1], n), l, T[:, k]) for k in range(P.shape[1])], 1); w = np.exp(-.5 * (np.arange(-3 * s, 3 * s + 1) / s) ** 2); w /= w.sum(); E = np.r_[2 * T[0] - T[3 * s:0:-1], T, 2 * T[-1] - T[-2:-3 * s - 2:-1]]; T = np.stack([np.convolve(E[:, k], w, "valid") for k in range(P.shape[1])], 1)
    return T


def contour_ilot():
    """bord de l'ilot dans son plan moyen, de la fin de l'arete droite (A_B) au pied du S, en passant par-dessus la bouche : trace rouge de l'utilisateur sur la photo du vrai 960 (audit, point 5), releve par porte/releve_ilot.py"""
    def f():
        A = np.array([A_B, A_B + .25]); D = sur_dessus(_xe(A) + R1, A); av = np.array([(-1.15, -1.88), (-.30, -1.86), (.42, -1.66), (.86, -1.24)]); arc = np.array([(r * math.cos(w), r * math.sin(w)) for w, r in zip(np.radians([-28, -6, 16, 38, 60, 84, 108, 130]), [1.26, 1.22, 1.20, 1.24, 1.32, 1.40, 1.44, 1.45])]); S_ = np.array([[_pch(a, PP.XF) - float(plage(a)) + .01, y, a] for a, y in BORD_S[::-1]])
        e = sur_dessus(np.array([_pch(A_J + .02, PP.XF) + .12]), np.array([A_J + .02])); return _lisse(np.concatenate([uv_(D), av, arc, uv_(S_), uv_(e)]))
    return memo("ci", f)


# ------------------------------------------------------------------ relief du panneau (sans l'ilot, qui est pose dessus)
def relief(q):
    """hauteur (mm) du panneau devant S : le creux du levier au-dessus du jonc (bord franc contre la bande arriere, epaulement en pente sous la ceinture), le renfoncement de l'echelle au-dessous"""
    q = K._q(q); P = K.point(q); y, a = P[:, 1], P[:, 2]; d = -K.C("porte_pilote").proche(q)[1]; dc = (K._y_ceinture(a) - y) * IN; xf = _pch(a, PP.XF); yl = y_dessus(xf, a); j = y_jonc(a); av = np.where(a > -127, _s(d, 10, 46), 1.0); dans = a > a_bande(y) - .02
    b = PP.e_x(q, xf, 1) * _rampe(dc, np.interp(a, [-138, -121], [15, 8]), np.interp(a, [-138, -129, -125.5, -121], [82, 58, 40, 37]), .34) * av * _s(y, j + .06, _pch(a, YT) - .30); t = np.clip((y - yl) / .46, 0, 1); b = b + av * _s(y, j, j + .55) * 7.0 * _s(-b, 3, 14) * (1 - t) ** 2 * _s(-a, 121.9, 124.0)
    n = -(NICHE_B + (NICHE_E - NICHE_B) * _s(y, -4.2, -3.0)) * _s(a, -125.32, -124.78) * _s(d, 16, 32) * (1 - _s(y, j - .62, j - .12));          # le renfoncement se referme sous l'accoudoir : pas de vide noir entre les deux panneaux
    ab = a_bande(y); yb, yt = _pch(a, YB), _pch(a, YT)
    enf = -13.0 * np.where(y > j, 1.0, _s(a, ab + JOUR - .02, ab + JOUR + .12)) * (1 - _s(a, -136.2, -134.4)) * _s(y, yb + .10, yb + .34) * (1 - _s(y, yt - .52, yt - .26))          # derriere le bout de l'accoudoir, a fleur de la peau : les deux panneaux s'enfoncent, leur joint ne le perce pas
    return np.where(y > j, b * dans, n) + enf


def fin(q): P = K.point(q); y, a = P[:, 1], P[:, 2]; yl = y_dessus(_pch(a, PP.XF), a); j = y_jonc(a); d = -K.C("porte_pilote").proche(K._q(q))[1]; n = (y < j + .05) & (a > -125.7) & ((a < -124.5) | (d < 36) | (y > j - .8)); c = (np.abs(a - a_bande(y) - JOUR - .1) < .4) & (y > _pch(a, YB) - .15) & (y < j + .1); return np.where(c, .4, np.where(n, .5, np.where((y > yl - .1) & (y < yl + .5) & (a < -122), .6, 1.0)))


def cache(q):
    """panneau enferme dans l'accoudoir ou sous l'ilot"""
    P = K.point(q); y, a = P[:, 1], P[:, 2]; s = ((a > a_bande(y) + .03) & (a < -119.5) & (y > _pch(a, YB) + .45) & (y < _pch(a, YT) - .45)); g = np.flatnonzero((a > -123.5) & (a < -117.0) & (y > 1.6) & (y < 7.4) & ~s)
    if len(g):
        X = K._pose(K._q(q)[g], 0.0, relief)[0]; U = uv_(X); C_ = np.r_[contour_ilot(), uv_(sur_dessus(np.array([21.6, 21.2]), np.array([-124.5, -122.0])))]; x1, y1 = C_.T; x2, y2 = np.roll(C_, -1, 0).T; k = (y1[None] > U[:, 1:]) != (y2[None] > U[:, 1:]); xi = x1 + (U[:, 1:] - y1) * (x2 - x1) / np.where(y2 == y1, 1, y2 - y1); ins = (k & (U[:, :1] < xi)).sum(1) % 2 == 1
        ds = np.sqrt(((U[:, None] - C_[None]) ** 2).sum(2)).min(1); s[g] = ins & (ds > .30) & (champ(X) < -.22)
    return s


def bande_c(): return memo("bc", lambda: K.ligne(np.array([K.flanc(np.array([y]), a_bande(np.array([y])), 1)[0] for y in np.linspace(-.4, 11.5, 40)]), .06))
def jonc_c(): return memo("jc", lambda: K.ligne(np.array([K.flanc(y_jonc(np.array([a])), np.array([a]), 1)[0] for a in np.linspace(-145.4, -113.6, 120)]), .10))


def garniture_bas():
    """trois morceaux, comme sur le vrai 960 : la bande plate arriere au ras de la peau, le panneau du creux, le panneau du bas avec le vide-poche et le renfoncement de l'echelle (meme matiere partout)"""
    R = K.C("porte_pilote").decale(-(K.JEU_PORTE - 1.5) / 2); q_ = PP._vers_q; B_, J = bande_c(), jonc_c(); C = PP.COINS; po = ouverture(); V = PP.places_voyants()[3:]; vo = [PP.cercle_S(q, r) for q, r in V]; yj = lambda q: K.point(q)[1] > y_jonc(K.point(q)[2]) if np.ndim(q) == 1 else None
    haut = K.contour(["ceinture_g", (R, q_(5, -115.75)), J, B_], q_(6.5, -130), 1.5, [C, C, C, C]); bas = K.contour([(R, q_(-8.5, -124)), J], q_(-3.4, -130), 1.5, [C, C]); bande = K.contour([(R, q_(6, -143.7)), "ceinture_g", B_, J], q_(5, -142), 1.5, [C, C, 2.6, 2.6])
    vh = [i for i, (q, _) in enumerate(V) if K.point(np.atleast_2d(q))[0, 1] > y_jonc(K.point(np.atleast_2d(q))[0, 2])]; vb = [i for i in range(len(V)) if i not in vh]; k = dict(relief=relief, cache=cache, tol_mm=.4, tol_deg=10.0, fin=fin)
    m = PP.panneau_(haut, [trou_bouton()] + [vo[i] for i in vh], bord_mm=1.0, pas_mm=16, pas_trous=[6] + [5] * len(vh), maille_mm=(11., 30.), grille=PP.grille_bas(1), **k) + PP.panneau_(bas, [po] + [vo[i] for i in vb], bord_mm=1.2, pas_mm=20, pas_trous=[8] + [5] * len(vb), maille_mm=(16., 16.), **k)
    return (m + PP.panneau_(bande, [], bord_mm=1.2, pas_mm=16, maille_mm=(40., 40.)) + mur_bande()).etiquette(BAS) + cuvette_bouton() + vide_poche() + PP.voyants(V, relief)[0]


def _rep_bouton():
    """repere du bouton de deverrouillage : X vers l'avant, Z vers la cabine, d'equerre au fond du creux ; z = 0 au point BOUTON"""
    y, a = PP.BOUTON[1], PP.BOUTON[2]; h = .5; Z = _n(np.array([-1.0, 0, -(float(_pch(a + h, PP.XF)) - float(_pch(a - h, PP.XF))) / (2 * h) * -1.0])); X = _n(np.array([0, 0, 1.0]) - Z[2] * Z); return X, np.cross(Z, X), Z, float(_pch(a, PP.XF)) - PP.BOUTON[0]


def cuvette_bouton(n=56):
    """collerette moulee dans la matiere du panneau, trou noir au milieu (p14, N964BL) : il n'y a pas de bague noire sur le vrai avion"""
    X, Y, Z, e = _rep_bouton(); w = np.arange(n) * 2 * np.pi / n; c = np.cos(w)[:, None] * X + np.sin(w)[:, None] * Y; g = lambda pr: np.stack([PP.BOUTON + c * r + Z * z for r, z in pr])
    a = [(1.045, -e - .03), (1.02, -e + .010), (.975, -e + .048), (.92, -e + .072), (.85, -e + .080), (.765, -e + .068), (.69, -e + .038), (.625, -e - .010), (.588, -e - .060), (.576, -e - .12)]; b = [(.576, -e - .12), (.572, -e - .30), (.566, -e - .52), (.02, -e - .52)]
    return PP.nappe(g(a), BAS, Z, True) + PP.nappe(g(b), NOIR, Z - c * .5, True)


def trou_bouton():
    """trou du panneau sous la collerette (rayon .80 po)"""
    X, Y, Z, e = _rep_bouton(); w = np.arange(40) * 2 * np.pi / 40; P = PP.BOUTON - Z * e + .80 * (np.cos(w)[:, None] * X + np.sin(w)[:, None] * Y); return K.boucle(np.array([K.flanc(np.array([p[1]]), np.array([p[2]]), 1)[0] for p in P]), .02)


def bouton():
    """bouton noir au fond de la cuvette ; meme noeud, meme axe et meme course que l'ancien"""
    import pieces_fus_porte_pilote as PO
    from geo import revolution
    e = _rep_bouton()[3]; z = -e - .10; return revolution([(z - .16, 0), (z - .16, .54), (z - .03, .54), (z - .008, .525), (z, .49), (z - .012, .40), (z - .026, .20), (z - .03, 0)], 36, "plastique_noir", seuil=50).T(PO.rep_int(PO.MV.BOUTON))


def mur_bande():
    """flanc droit de la bande, de son chant au fond du creux"""
    c = bande_c(); l = c.stations(8.0, 1.0, .2); P = K.point(c.a(l)); g = (P[:, 1] > 2.12) & (P[:, 1] < K._y_ceinture(P[:, 2]) - .10); l = l[g]; q = c.a(l); s = 1.0 if K.point(q + c.normale(l) * .05)[len(l) // 2, 2] < P[g][len(l) // 2, 2] else -1.0; b = np.minimum(relief(q - s * c.normale(l) * (1.4 / IN)), -.5); Q = q + s * c.normale(l) * (.35 / IN)          # .40 mm devant la retombee de la bande : au meme endroit, les deux parois clignotaient
   
    return PP.nappe(np.stack([K.point(q - s * c.normale(l) * (.45 / IN), np.full(len(l), -1.0)), K.point(Q, np.full(len(l), -1.5)), K.point(Q, .5 * b - 2.3), K.point(Q, b - 3.0)]), BAS, np.array([0, 0, 1.0]))          # le haut passe derriere la retombee : plus de jour en pointille le long de l'arete (vu sur la copie 9)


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


W_ = np.array([90, 74, 58, 42, 26, 10, -6, -20.0]); NR = len(W_)                      # rangs du rouleau


def section(A):
    """joue de l'accoudoir aux stations A : rouleau (NR rangs), filet (4), joue (3), bord bas (3), dessous (2) ; (20, n, 3)"""
    r1 = np.full(len(A), R1); xe = _xe(A); yb = _pch(A, YB); xs = K.point(K.flanc(_pch(A, YT) - .4, A, 1))[:, 0]; fi = xe + r1; y0 = _pch(A, YT) + _pch(A, TX) * (r1 - R1); yc, xc = y0 - r1, xe + r1; p = np.arctan(_pch(A, TX)); R = []; g = np.full(len(A), .62)
    for w in W_: t = np.radians(w) + p * _s(w, 40, 90); R.append(np.stack([xc - r1 * np.cos(t), yc + r1 * np.sin(t), A], 1))
    e = np.radians(-20); xg, yg = xc - r1 * math.cos(e), yc + r1 * math.sin(e); xj = xe + r1 * .10 + .022 * g
    R += [np.stack([xg + .034 * g + .002, yg - .018, A], 1), np.stack([xg + .038 * g + .004, yg - .038, A], 1), np.stack([xj + .010 * g, yg - .060, A], 1), np.stack([xj, yg - .085, A], 1)]; h = np.maximum((yg - .085) - (yb + R2), .02); xk = xj + .06 * np.clip(h, 0, 2) / 2
    for f in (.3, .65, 1): R.append(np.stack([xj + (xk - xj) * f - .010 * math.sin(math.pi * f), yg - .085 - h * f, A], 1))
    for w in np.radians([30, 60, 90]): R.append(np.stack([xk + R2 - R2 * np.cos(w), yg - .085 - h - R2 * np.sin(w), A], 1))
    yy = yg - .085 - h - R2; xd = np.maximum(xs + .30 + .48 * _s(A, -126.4, -125.5), xk + R2 + .1); return np.stack(R + [np.stack([(xk + R2 + xd) / 2, yy + .01, A], 1), np.stack([xd, yy + .02, A], 1)])


def _tourne():
    """la joue apres A_B : elle tourne avec le bord de l'ilot, monte a droite de la bouche d'air, passe dessus et finit en bord en S ; (20, n, 3), normales du premier rang"""
    U = contour_ilot(); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(U, axis=0), axis=1))]; n = 78; U = np.stack([np.interp(np.linspace(0, l[-1], n), l, U[:, k]) for k in (0, 1)], 1); X, N = surface(U); s = np.linspace(0, 1, n); T = _n(np.cross(np.gradient(X, axis=0), N)); C, nb, *_ = _axes(); ce = X.mean(0); T = T * np.sign(((X - ce) * T).sum(1).mean())
    h = _n(np.cross([0, 1.0, 0], nb)); h = h * np.sign(h[2]); ie = int(np.argmax((X - C) @ h)); se = s[ie]; r = np.interp(s, [0, se * .8, se * 1.35, 1], [R1, .24, .17, .15]); f0 = np.radians(110) + math.atan(float(_pch(A_B, TX))); f1 = math.radians(94); w = 1 - _s(s, 0, se * .7); R = []
    a_ = np.array([math.radians(90 - q) + (f0 - math.radians(110)) * (1 - float(_s(q, 40, 90))) for q in W_]); an = a_[:, None] * w + (f1 * np.linspace(0, 1, NR))[:, None] * (1 - w); R = [X + T * (r * np.sin(q))[:, None] + N * (r * (np.cos(q) - 1))[:, None] for q in an]; Xr = R[-1]; q = an[-1]; D = T * np.cos(q)[:, None] - N * np.sin(q)[:, None]
    lim = lambda y: np.interp(y, [1.6, 4.5, 7.3, 9], [-116.42, -116.12, -115.85, -115.7]); F = np.zeros_like(X)          # pied : la ou la ligne qui descend du bord touche le panneau, sans passer le bord avant de la porte
    L = np.linspace(.02, 4.2, 70); Z = Xr[None] + D[None] * L[:, None, None]; qz, ez = K.vers_carte(Z.reshape(-1, 3))[:2]; G = (np.ravel(ez) - relief(qz)).reshape(len(L), n)
    for i in range(n):
        k = np.flatnonzero((G[:, i] < -1.0) | (Z[:, i, 2] > lim(Z[:, i, 1]))); F[i] = Z[k[0] if len(k) else -1, i]
    ch = [(0, -120.9, 1.22, 25.0), (.25, -119.4, 1.36, 23.0), (.46, -118.0, 1.50, 15.0), (.60, -117.0, 1.66, 5.0), (.68, -116.55, 2.0, 1.0), (.80, -116.35, 3.0, 0), (.93, -116.25, 4.1, 0)]; j = np.flatnonzero(s < se); z = s[j] / se; Fe = K.vers_carte(F[ie:ie + 1])[0]; P3 = np.array([K.point(K.flanc(np.array([y]), np.array([a]), 1), e)[0] for _, a, y, e in ch] + [F[ie]]); kz = [c[0] for c in ch] + [1.0]
    for k in range(3): F[j, k] = PP._pch(z, list(zip(kz, P3[:, k])))
    fq = K.vers_carte(F)[0]; g_ = np.arange(-12, 13); w_ = np.exp(-.5 * (g_ / 2.6) ** 2); w_ /= w_.sum()                                # pied lisse sur la carte du panneau, puis repose sur lui : le flanc avant etait un polygone
    for _ in range(2): E_ = np.r_[2 * fq[0] - fq[12:0:-1], fq, 2 * fq[-1] - fq[-2:-14:-1]]; fq = np.stack([np.convolve(E_[:, k], w_, "valid") for k in (0, 1)], 1)
    Fl_ = K._pose(fq, -1.0, relief)[0]; b_ = (_s(s, .04, .14) * (1 - _s(s, .60, .72)))[:, None]; F = F * (1 - b_) + Fl_ * b_
    lg = np.linalg.norm(F - Xr, axis=1, keepdims=True); De = _n(F - Xr); Dg = np.where((s < se)[:, None], _n(De * .8 + D * .5), De); H = lambda t: (2 * t ** 3 - 3 * t ** 2 + 1) * Xr + (t ** 3 - 2 * t * t + t) * D * lg + (-2 * t ** 3 + 3 * t * t) * F + (t ** 3 - t * t) * Dg * lg
    R += [H(t) for t in (.012, .026, .042, .062, .38, .70, 1.0)]; nS = np.concatenate([K.normale(K.vers_carte(F)[0])]); ef = np.ravel(K.vers_carte(F)[1]); Zm = np.maximum(6.5, np.where(F[:, 1] < y_jonc(F[:, 2]) + .1, ef + NICHE_E + 4, 0)); R += [F - nS * (Zm * z_)[:, None] / IN for z_ in (.18, .37, .55, .77, 1.0)]; P = np.stack(R)
    S0 = section(np.array([A_B]))[:, 0]; P = P + (S0 - P[:, 0])[:, None] * (1 - _s(s, 0, se * .45))[None, :, None]; z_ = (1 - _s(s, .86, .985))[None, :, None]; P = X[None] + (P - X[None]) * z_ - N[None] * (1 - z_) * (np.arange(len(P)) * .004)[:, None, None]; return P, N, U          # au pied du S, le bord roule s'efface dans la surface au lieu de finir en corne


def cisaille(P, A):
    """le bout arriere devient parallele a la bande plate, a 1,4 mm d'elle ; l'effet s'eteint en 115 mm"""
    P = P.copy(); P[..., 2] += (a_bande(P[..., 1]) + JOUR - A0) * (1 - _s(A, A0, A0 + 4.5)); return P



def accoudoir():
    """(maille, points de la bande, stations) : dessus arriere, bande (rouleau, joue) d'un bout a l'autre, ilot"""
    spe = np.array([A_J, A_B]); A = np.unique(np.r_[np.linspace(A0, A_B, 56), spe]); k = np.isin(A, np.r_[spe, A0]); A = A[k | (np.abs(A[:, None] - spe).min(1) > .11)]; nA = len(A)
    P1 = section(A); P2, N2, U2 = _tourne(); g = A <= A_J + 1e-6; Ad = A[g]; nd = len(Ad); fi = P1[0, g, 0]; xw = np.minimum(pied(Ad)[:, 0] + .22, _pch(Ad, PP.XF) + .3); D = cisaille(np.stack([sur_dessus(xw + (fi - xw) * f, Ad) for f in (0, .17, .34, .51, .68, .85)] + [P1[0, g]]), Ad); P1 = cisaille(P1, A); B = np.concatenate([P1, P2[:, 1:]], 1)
    m = PP.nappe(B, BAS, np.array([-.8, .6, 0.])); d = PP.nappe(D, BAS, np.array([0, 1.0, 0])); k = B.shape[1]; N0 = d.N.reshape(7, nd, 3)[-1] + m.N.reshape(len(B), k, 3)[0, :nd]; N0 = _n(N0); d.N[6 * nd:] = N0; m.N[:nd] = N0; ne = _n(np.stack([-_pch(A[nd:], TX), np.ones(nA - nd), -np.gradient(_pch(A, YT), A)[nd:]], 1)); m.N[nd:nA] = ne; m.N[nA:k] = N2[1:]
    bo = np.concatenate([D[:-1, 0], B[:, 0]]); ce = np.array([_xe(np.array([A0]))[0] + .42, 2.95, 0]); ce[2] = float(a_bande(2.95)) + JOUR; mb = PP.nappe(np.stack([bo, ce + (bo - ce) * .5, ce + (bo - ce) * .02]), BAS, np.array([0, 0, -1.0]))          # bout ferme, de la matiere de l'accoudoir : il passe derriere la bande (F-HAHF)
    # ilot : bord = joint avec le dessus (points memes), rouleau, S
    X0 = np.concatenate([D[:, -1][::-1][:1] * 0 + P1[0, nd - 1:nA], P2[0, 1:], D[:-1, -1]]); C, n, u, v, r = PP.trou_buse(1)[1]; w = np.linspace(0, 2 * np.pi, 49)[:-1]; ci = C + r * (np.cos(w)[:, None] * u + np.sin(w)[:, None] * v); tr = trou_tirette(); loops = [uv_(X0), uv_(ci), uv_(tr)]
    aire = lambda q: (q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1)).sum(); loops = [q if aire(q) > 0 else q[::-1] for q in loops]; Q, F = K.remplit(loops, (6.0, 6.0)); S_, NS = surface(Q); n0 = len(X0); V0 = X0 if aire(uv_(X0)) > 0 else X0[::-1]; S_[:n0] = V0; i = Maille(S_, NS, F, Q * IN, BAS)
    d.N[np.arange(1, 6) * nd + nd - 1] = surface(uv_(D[1:6, -1]))[1]          # meme ombrage de part et d'autre du joint dessus / ilot
    f = S_[F[:, :3]]; s = (np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]) * NS[F[:, 0]]).sum(1); i.F = np.where((s < 0)[:, None] & (F[:, 3:] < 0), F[:, [0, 2, 1, 3]], np.where((s < 0)[:, None], F[:, [0, 3, 2, 1]], F)); fb = PP.nappe(np.stack([ci, ci - n * .74]), NOIR, np.broadcast_to(C - ci, (2, len(ci), 3)), True)
    fb = fb + PP.nappe(np.stack([ci - n * .74, C - n * .74 + (ci - C) * .02]), NOIR, n, True); return K.detend(m + d + i + fb + mb), B, np.r_[A, np.full(k - nA, A_B)]


def couture(P, A, r=2):
    """piqure sur l'epaule du rouleau, du bout arriere jusqu'a droite de la bouche d'air"""
    X = P[r]; N = _n(np.cross(np.gradient(X, axis=0), P[r + 1] - P[r - 1])); N = N * np.sign(N @ [-.7, .7, 0])[:, None]; k = int(np.argmin(X[:, 0] + 10 * (X[:, 2] < -119.5))); g = (X[:, 2] > A0 + .25) & (np.arange(len(X)) < k + 4); return X[g], N[g]


def trait_pied(L=1.5):
    """fin trait sombre entre le panneau et le dessus de l'accoudoir, qui finit la ou l'ilot commence"""
    A = np.linspace(-139.7, -124.0, 90); o = pied(A); x, a = o[:, 0], o[:, 1]; w = L / IN * np.minimum(1, np.minimum(_s(A, -139.75, -138.7), _s(-A, 123.95, 125.0)) + .12); P = np.stack([np.stack([x + .02, y_dessus(x + .02, a) + .012, a], 1), np.stack([x - w, y_dessus(x - w, a) + .012, a], 1)]); return PP.nappe(P, NOIR, np.array([0, 1.0, 0]))


def coupe_basse():
    """fin joint entre le retour de garniture et le panneau du vide-poche, du bord de la porte a la fente (y 2,08)"""
    a = np.linspace(-141.78, FENTE_A - .05, 14); q = K.flanc(np.full(len(a), 2.045), a, 1); q2 = K.flanc(np.full(len(a), 2.11), a, 1); return PP.nappe(np.stack([K._pose(q, .25, relief)[0], K._pose(q2, .25, relief)[0]]), NOIR, np.array([-1.0, 0, 0]))


# ------------------------------------------------------------------ platine de la tirette, bouche d'air
def trou_tirette():
    """trou de la platine dans l'ilot : son contour, 1,5 mm en dedans, pose sur la surface"""
    M = repere_tirette(); L, H, k = TIR["L"] - .12, TIR["H"] - .12, TIR["k"]; q = np.concatenate([np.linspace(a, b, n, endpoint=False) for a, b, n in (((-L / 2, -H / 2), (L / 2, -H / 2), 14), ((L / 2, -H / 2), (L / 2, H / 2), 5), ((L / 2, H / 2), (-L / 2, H / 2), 14), ((-L / 2, H / 2), (-L / 2, -H / 2), 5))]); X = np.c_[q[:, 0] - k * q[:, 1], q[:, 1], np.zeros(len(q)), np.ones(len(q))] @ M.T; return surface(uv_(X[:, :3]))[0]


def repere_tirette():
    """plan de la platine : moyenne de la surface reelle de l'ilot sous son contour, releve pour qu'aucun coin ne s'enfonce"""
    def f():
        a, x = TIR["a"], TIR["x"]; h = .05; p = lambda x, a: np.array([x, float(y_dessus(np.array([x]), np.array([a]))[0]), a]); X = p(x + .106 * h, a + h) - p(x - .106 * h, a - h); D = p(x + h, a) - p(x - h, a); Z = _n(np.cross(X, D)); Z = Z * np.sign(Z[1]); X = _n(X); o = p(x, a); g = np.linspace(-.5, .5, 7); U, V = [v.ravel() for v in np.meshgrid(g * TIR["L"], g * TIR["H"])]; U = U - TIR["k"] * V
        for _ in range(4): Y = np.cross(Z, X); S = surface(uv_(o + U[:, None] * X + V[:, None] * Y))[0]; c = S.mean(0); w = np.linalg.svd(S - c)[2][2]; Z = w * np.sign(w[1]); X = _n(X - (X @ Z) * Z); o = o + ((c - o) @ Z) * Z
        M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = X, np.cross(Z, X), Z, o + (.012 + max(0.0, float(((S - o) @ Z).max()))) * Z; return M
    return memo("rt", f)


def tirette():
    """platine satinee en parallelogramme : cadre plat a bords ronds, fente noire cote paroi, barrette bombee cote siege"""
    import formes as X
    from geo import garde_sens; from pieces_fus_porte_pilote import coque
    M = repere_tirette(); L, H, k = TIR["L"], TIR["H"], TIR["k"]; DL, DH = .26 * L, .40 * H          # platine pleine et fente a bouts ronds : 74 % de la longueur, 60 % de la largeur [O p02 ; N1253C, images 03 et 21]
    def bi(dl, dh, r, z, cy=0.0): q = np.array(X.rect(L - dl, H - dh, r, pas=20), float); return np.c_[q[:, 0] - k * q[:, 1], q[:, 1] + cy, np.full(len(q), z)]
    N_ = [bi(0, 0, .05, -.22), bi(0, 0, .05, .004), bi(.018, .018, .045, .018), bi(.060, .050, .040, .024)] + [bi(DL + e, DH + e, (H - DH - e) * .47, z) for e, z in ((0, .022), (.022, .010), (.040, -.03), (.045, -.24))]
    p = X.lisse(coque(np.stack(N_[::-1], 1), "inox", ferme=True), 35); f = bi(DL + .045, DH + .045, (H - DH - .045) * .47, -.24); p.ajoute(f, [tuple(range(len(f)))], [[(v[0], v[1]) for v in f]], NOIR)          # sens : metal et fond noir vus du dessus (le jeu ne dessine pas une face vue de dos)
    n = 9; W = np.linspace(-1, 1, n); l = L - DL - .10; e_ = (H - DH) / (H - .23); b = []          # barrette : dos rond, bouts qui plongent
    for w in W: y = (-.110 + .165 * w) * e_; z = .000 - .080 * w * w; xx = np.linspace(-l / 2, l / 2, 25); b.append(np.c_[xx - k * y, np.full(25, y), z - .075 * np.clip((np.abs(xx) - l / 2 + .34) / .34, 0, 1) ** 2])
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
