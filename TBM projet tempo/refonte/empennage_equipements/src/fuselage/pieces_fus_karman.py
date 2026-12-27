# -*- coding: utf-8 -*-
"""Raccords d'aile (karman) du TBM 960 : carenages gauche et droit, coin porte par la porte de cabine, porte a oxygene, emplanture nue avec ses ferrures, nervure de fermeture, trappes du ventre.

La surface du carenage est une nappe unique qui fait le tour du raccord, decrite a gauche (x > 0) ; la droite est son miroir.
  t = station le long de la nappe : du bec arriere (t = -232.28) vers l'avant par le HAUT (t = a jusqu'a A_NEZ), puis l'eventail du nez, puis vers l'arriere par le DESSOUS (t = T_BAS - a).
  s = position dans la section, de 0 (bord pose sur la peau) a 5 (bord du cote de l'aile, ou pli derriere le bord de fuite).
Chaque section est une ligne brisee de sept sommets A A2 B V3 V4 P E adoucie par une moyenne glissante de largeur variable :
  A..B : bride posee sur la peau (rang de vis) ; V3 V4 : epaules (gorge du conge en haut, bossage en dessous) ; P : bord de l'aile ; E : prolongement.
Cotes : bord superieur F.KARMAN_HAUT ; sections triangulees sur N330KT et N2PD (vis, ecart .01 a .05 po), pli arriere et bec sur N90KJ et F-HAHF, contour cote aile sur N330KT, N960DH et un TBM 980."""
import heapq, math, os
import numpy as np
import cotes_fuselage as F, surface_lisse, tolerie as T
S = surface_lisse.Peau()                          # la peau maillee : sans la marche de 2 a 3 mm a 125 degres, qui pliait le nez du carenage
import mouv_fus_karman as MV
from dessins_fus_karman import TAILLES

DECORS, LIGNES = [], []
try:
    import geo, formes
    from geo import tessellate_polygon, Vector
except Exception:                                 # hors de Blender : seulement les calculs
    geo = formes = None
PI = math.pi
EP, D_EXT = .06, .07                              # epaisseur vue du carenage ; hauteur de sa face sur la peau
A_NEZ, A_BF, A_BEC = -134.0, -196.0, -232.28      # debut de l'eventail du nez, bord de fuite a l'emplanture, pointe du bec
A_JOINT1 = -175.30                                # joint transversal de la bande superieure (bras 5,55) [M]
A_JOINT_NEZ = -131.0                              # joint transversal sous le nez [R]
X_BORD = F.X_NERVURE                              # bord du cote de l'aile
NOR = float(os.environ.get("KARMAN_NOR", .022))      # allegement de la face vue des carenages : ecart admis sur les normales (rad)
LISSE_NEZ = float(os.environ.get("KARMAN_LN", 1.2))      # ecart-type du lissage des sections du nez, le long de la nappe (po)
CREUX = .035                                      # demi-largeur des joints entre carenages
TOL_BORD = float(os.environ.get("KARMAN_TB", .016))      # corde admise le long des bords courbes (po)


def tab(*P):
    """table (x, y) dans n'importe quel ordre -> fonction lisse."""
    P = np.array(sorted(P), float); return S.pchip(P[:, 0], P[:, 1])


def egal(P, sigma=5.0, passes=3, pas=.1):
    """table -> courbe sans a-coups : filtre gaussien compense (la courbe ne retrecit pas), bouts prolonges en ligne droite. Efface le bruit des releves (moins de .08 po)."""
    x, y = np.array(sorted(map(tuple, P)), float).T; m = 5 * sigma; g = np.arange(x[0] - m, x[-1] + m + pas / 2, pas); v = S.pchip(x, y)(np.clip(g, x[0], x[-1])); p0, p1 = (y[1] - y[0]) / (x[1] - x[0]), (y[-1] - y[-2]) / (x[-1] - x[-2]); v = np.where(g < x[0], y[0] + p0 * (g - x[0]), np.where(g > x[-1], y[-1] + p1 * (g - x[-1]), v))
    k = np.arange(-int(4 * sigma / pas), int(4 * sigma / pas) + 1) * pas; w = np.exp(-.5 * (k / sigma) ** 2); w /= w.sum(); h = len(k) // 2; G = lambda c: np.convolve(np.r_[2 * c[0] - c[h:0:-1], c, 2 * c[-1] - c[-2:-h - 2:-1]], w, "valid"); z = G(v)
    for _ in range(passes - 1): z = z + G(v - z)
    return lambda q: np.interp(q, g, z)


# ------------------------------------------------------------------ lignes maitresses, cote gauche
_H = [p for p in F.KARMAN_HAUT if -227 < p[0] < -142] + [(-140.5, -9.66), (-133.9, -10.80)]      # les deux points avant de F sont .06 et .20 po trop hauts sur N330KT, N960DH et F-HAHF
Y_HAUT = tab(*_H, (-229.3, -16.38), (-230.0, -16.54), (-230.6, -16.69), (-231.05, -16.81), (-231.45, -16.96), (-231.8, -17.18), (-232.02, -17.42), (-232.18, -17.69), (A_BEC, -17.98))                    # bord superieur sur le flanc ; bout arrondi releve sur N90KJ [M]
AILE_HAUT = egal([(-134, -14.0), (-138.5, -13.45), (-142, -13.3), (-145.5, -13.35), (-149, -13.75), (-153, -14.35), (-157.5, -15.1), (-162, -15.85), (-166, -16.5), (-170, -17.2), (-174, -17.95), (-178, -18.95), (-182, -20.0), (-186, -21.1), (-190, -22.25), (-193.5, -23.2), (-196, -23.96)])      # extrados a l'emplanture
AILE_BAS = tab((-134, -23.85), (-138, -24.25), (-144.4, -24.7), (-152, -25.15), (-160, -25.45), (-168, -25.55), (-176, -25.4), (-184, -25.05), (-190, -24.65), (-196, -23.963))      # intrados
Y_PLI = S.lisse(*np.array([(-240, -17.4), (-236, -17.75), (A_BEC, -17.98), (-229.6, -18.62), (-227.0, -19.12), (-223.5, -19.81), (-219.6, -20.56), (-215.5, -21.24), (-211.5, -21.89), (-207.4, -22.59), (-203.3, -23.16), (-199.2, -23.59), (-196, -23.95), (-192, -25.05)], float).T, pas=.5, sigma=.9)      # sommet du pli derriere le bord de fuite : regle pour que l'arete arrondie passe par les releves de N90KJ (hauteur) et de F-HAHF, porte ouverte (largeur) [M]
PENTE = S.lisse(*np.array([(-240, .27), (-232.7, .29), (-229.6, 0.252), (-227.0, 0.253), (-223.5, 0.284), (-219.6, 0.306), (-215.5, 0.330), (-211.5, 0.369), (-207.4, 0.395), (-203.3, 0.422), (-199.2, 0.480), (-196, .465), (-190, .45), (-185, .425), (-180, .40), (-175, .37), (-168, .30), (-160, .21), (-150, .13), (-142, .08), (-134, .05), (-126, .04)], float).T, pas=1., sigma=1.6)      # inclinaison du flanc du carenage vers l'exterieur (dx / dy) [M]
LEVE = tab((A_BEC, .0), (-231, .02), (-228, .10), (-222, .24), (-215, .32), (-196, .32), (-190, .29), (-184, .23), (-177, .12), (-168, .0), (-134, .0))      # le bas de la bride s'ecarte de la peau vers l'arriere : vis triangulees sur N330KT et N2PD [M]
BOMBE = tab((A_BEC, .0), (-217, .0), (-209, .14), (-203, .34), (-199.5, .36), (-196, .33), (-192, .25), (-188, .15), (-183, .04), (-179, .0), (-134, .0))      # le flanc du coin est un peu bombe (profil de la coupe sur N2PD) [M]
BRIDE = tab((A_BEC, .0), (-232.15, .08), (-231.6, .34), (-230, .75), (-226, 1.3), (-220, 1.75), (-212, 1.9), (-175, 1.9), (-150, 1.85), (-134, 1.7))
W_GORGE = tab((-232.7, .4), (-228, 1.5), (-215, 3.0), (-200, 3.0), (-197.0, .5), (-196, .15), (-193, .6), (-190, 1.0), (-185, 1.55), (-175, 2.1), (-168, 3.2), (-160, 4.4), (-150, 5.0), (-134, 5.0))      # largeur de l'adouci au creux du conge
W_PLI = tab((A_BEC, .3), (-230.5, .9), (-227, 1.9), (-223, 2.7), (-218, 3.2), (-212, 2.9), (-206, 2.3), (-202, 1.55), (-199.2, .95), (-197.5, .55), (-196, .12))      # arrondi du pli : rayon 2 a 3 in vers le milieu, d'apres le degrade clair-sombre de N90KJ [M]
CREUX1 = tab((A_BEC, .0), (-225, .04), (-218, .095), (-212, .16), (-207, .235), (-203, .32), (-199, .41), (-196, .50), (-193, .59), (-190, .658), (-187, .728)); CREUX2 = tab((A_BEC, .0), (-225, .04), (-218, .10), (-212, .185), (-207, .30), (-203, .44), (-199, .64), (-196, .80), (-193, .93), (-190, 1.024), (-187, 1.127))      # renflement du dessous sous la corde, aux deux epaules, derriere a = -190 [E]
# bord interieur sur le ventre : (x, a) a l'avant, (y, a) derriere
_BX = np.array([(15.72, -134.0), (14.45, -137.7), (13.2, -141.3), (11.2, -146.9), (9.55, -154.5), (9.1, -158.4), (9.3, -162.5), (9.95, -168.7), (11.1, -174.0), (12.3, -179.4), (13.5, -185.7), (14.6, -192.1), (15.5, -198.6)])
_BY = np.array([(-24.4, -204.5), (-23.55, -209.8), (-23.15, -212.0), (-22.82, -214.0), (-22.47, -216.0), (-22.11, -218.0), (-21.72, -220.0), (-21.28, -222.0), (-20.78, -224.0), (-20.25, -226.0), (-19.72, -228.0), (-19.20, -230.0), (-18.90, -231.0), (-18.68, -231.5), (-18.50, -231.8), (-18.30, -232.05), (-18.14, -232.2), (-17.98, A_BEC)])      # N90KJ [M]
BRIDE_BAS = tab((A_BEC, .0), (-232.15, .08), (-231.6, .30), (-230, .7), (-226, 1.2), (-220, 1.6), (-210, 1.8), (-150, 1.9), (-140, 1.6), (-134, 1.2))
Y_BOSSE = tab((-134, -24.75), (-136, -24.92), (-137.4, -25.27), (-138.6, -26.05), (-139.6, -26.7), (-140.6, -27.17), (-141.8, -27.4), (-143.5, -27.45), (-146, -27.33), (-150, -27.14), (-153, -27.13), (-156.5, -27.36), (-159, -27.56), (-162, -27.8), (-165, -27.9), (-168, -27.84), (-171, -27.62), (-175, -27.34), (-180, -26.92), (-186, -26.3), (-192, -25.6), (-196, -25.05))      # double bossage du dessous, silhouettes de cinq photos [M]
COIN_BOSSE = tab((-134, .0), (-136, .10), (-138, .28), (-140, .34), (-142, .18), (-145, .04), (-148, .0), (-196, .0))      # coin avant interieur du bossage, arrondi en ovale [M]
# eventail du nez : bord sur la peau (a, y), bord cote aile (a, y a |x| = X_BORD), recul de la gorge, sens de la course finale (y, a), bride
_NEZ = [((-131.0, -11.78), (-131.6, -14.60), 4.0, (.114, -.01), 1.5), ((-128.3, -13.08), (-129.4, -15.50), 4.0, (.114, -.03), 1.3), ((-126.13, -14.66), (-127.55, -16.75), 4.0, (.114, -.05), 1.1), ((-124.50, -16.52), (-126.25, -18.15), 4.1, (.11, -.07), .95), ((-123.68, -18.42), (-125.72, -19.25), 4.2, (.11, -.08), .85),
        ((-123.60, -19.98), (-125.55, -20.10), 4.2, (.11, -.08), .8), ((-124.30, -21.22), (-125.75, -20.92), 4.4, (.12, -.08), .85), ((-125.85, -22.37), (-126.45, -21.65), 4.7, (.14, -.07), .95), ((-128.25, -23.41), (-127.90, -22.42), 5.0, (.16, -.04), 1.0), ((-131.20, -23.98), (-130.70, -23.28), 5.0, (.19, -.01), 1.1)]


def _peau(P, d=D_EXT):
    """projette des points voisins sur la peau (rayon de la section), a la hauteur d."""
    P = np.asarray(P, float); return S.point(np.arctan2(P[:, 0], P[:, 1] - S.YC(P[:, 2])), P[:, 2], d)


_TAB = None


def _table():
    """sommets des sections (n, 7, 3) et largeurs d'adouci (n, 7) sur une grille fine de stations."""
    global _TAB
    if _TAB is not None:
        return _TAB
    # stations de construction : haut (t = a), nez, dessous
    ah = np.r_[A_BEC, -232.24, -232.15, -232.0, -231.75, -231.4, -230.8, -230.0, -229.3, np.linspace(-227.5, -200.5, 19), -199.3, -198.2, -197.3, -196.6, A_BF, -195.4, -194.7, -193.8, -192.8, -191.6, np.linspace(-190.4, A_NEZ, 38)]; ab = ah[::-1]
    n0 = np.array([[p[0][0], p[0][1]] for p in _NEZ]); n1 = np.array([[p[1][0], p[1][1]] for p in _NEZ])
    lm = .5 * (np.linalg.norm(np.diff(np.r_[[(A_NEZ, float(Y_HAUT(A_NEZ)))], n0, [(A_NEZ, -24.92)]], axis=0), axis=1) + np.linalg.norm(np.diff(np.r_[[(A_NEZ, -14.0)], n1, [(A_NEZ, -23.85)]], axis=0), axis=1))
    tn = A_NEZ + np.cumsum(lm); T_BAS = float(tn[-1] + A_NEZ); t = np.r_[ah, tn[:-1], T_BAS - ab]; nh, nn, nb = len(ah), len(n0), len(ab)
    # bord sur la peau : angle et bras
    th_b = np.r_[S.theta_x(_BX[:, 0], _BX[:, 1], True), S.theta_y(_BY[:, 0], _BY[:, 1], 1)]; ab_ = np.r_[_BX[:, 1], _BY[:, 1]]; f0, f1 = S.lisse(ab_[::-1], th_b[::-1], pas=.5, sigma=.8), S.pchip(ab_[::-1], th_b[::-1]); f2 = egal(np.stack([ab_, th_b], 1)); fb = lambda a: f2(a) + np.clip((-218.0 - a) / 8, 0, 1) * (f0(a) - f2(a)) + np.clip((-229.0 - a) / 1.5, 0, 1) * (f1(a) - f0(a))      # pas de lissage au bout arrondi du bec
    th = np.r_[S.theta_y(Y_HAUT(ah), ah, 1), S.theta_y(n0[:, 1], n0[:, 0], 1), fb(ab)]; a0 = np.r_[ah, n0[:, 0], ab]; A = S.point(th, a0, D_EXT); N = S.normale(th, a0)
    # bord cote aile, ou pli
    y0 = Y_HAUT(ah); f = BRIDE(ah); le = LEVE(ah); yB = y0 - f; xB = S.flanc(yB, ah, 1, D_EXT)[:, 0] + le; m = PENTE(ah); pl = ah <= A_BF
    yP = np.where(pl, Y_PLI(ah), AILE_HAUT(ah)); xf = xB + m * (yB - yP); e = X_BORD - xf; ro = np.maximum(np.where(e > .5, e, np.where(e < -.5, 0, .5 * (e + .5) ** 2)), .02)      # plat sur l'aile ; pres du bord de fuite le pied du flanc deborde le plan de nervure (jusqu'a .8 po), comme sur l'avion
    P_h = np.stack([xf + np.where(pl, 0, ro), yP, ah], 1); BP = np.stack([xB, yB, ah], 1) - P_h; lBP = np.linalg.norm(BP, axis=1); rt = .5 * lBP
    g_ = np.linspace(A_BEC, A_NEZ, 1201); k = np.linspace(-3, 3, 61); y4 = yP - np.where(pl, 0, .114 * ro); yg = np.interp(g_, ah, y4); ke = np.exp(-.5 * k ** 2); ke /= ke.sum(); ys = sum(w_ * np.interp(g_ + 2.4 * k_, g_, yg) for w_, k_ in zip(ke, k)); c = np.clip((10 - np.abs(ah - A_BF)) / 6, 0, 1); y4s = y4 + c * c * (3 - 2 * c) * (np.interp(ah, g_, ys) - y4)      # pied du flanc : hauteur sans cassure au bord de fuite
    V3h = np.stack([.5 * (xB + xf + m * (y4 - y4s)) + BOMBE(ah), .5 * (yB + y4s), ah], 1); d3 = V3h - P_h; lp = np.minimum(.02 + .52 * W_PLI(np.minimum(ah, A_BF)), .42 * lBP); V4h = np.where(pl[:, None], P_h + d3 / np.maximum(np.linalg.norm(d3, axis=1), 1e-9)[:, None] * lp[:, None], np.stack([xf, yP - .114 * ro, ah], 1)); xBF = float(np.interp(A_BF, ah, P_h[:, 0]))
    P_n = np.stack([np.full(nn, X_BORD), n1[:, 1], n1[:, 0]], 1); rn = np.array([p[2] for p in _NEZ]); en = np.array([(1, p[3][0], p[3][1]) for p in _NEZ]); en /= np.linalg.norm(en, axis=1, keepdims=True); V4n = P_n - rn[:, None] * en
    P_b = P_h[::-1].copy(); q = ab > A_BF; P_b[q, 1] = AILE_BAS(ab[q]); P = np.r_[P_h, P_n, P_b]
    fl = np.r_[f, [p[4] for p in _NEZ], BRIDE_BAS(ab)]
    # bride : sur la peau, vers le bord de l'aile
    D = P - A; E1 = D - (D * N).sum(1, keepdims=True) * N; E1[nh:nh + nn, 0] *= np.linspace(.2, 1, nn); E1 /= np.linalg.norm(E1, axis=1, keepdims=True); E1[:nh] = (0, -1, 0); E1[:nh] -= (E1[:nh] * N[:nh]).sum(1, keepdims=True) * N[:nh]; E1[:nh, 2] = 0; E1 /= np.linalg.norm(E1, axis=1, keepdims=True)
    A2 = _peau(A + .5 * fl[:, None] * E1); B = _peau(A + fl[:, None] * E1); A2[:nh, 0] += .38 * le; B[:nh, 0] += le
    # epaules
    Bb = B[nh + nn:]; Pb = P_b; dx = Pb[:, 0] - Bb[:, 0]; k1, k2 = .36, .74; yb = np.where(q, Y_BOSSE(np.maximum(ab, A_BF)), 0); lin = lambda k: Bb[:, 1] + k * (Pb[:, 1] - Bb[:, 1])
    y1 = np.where(ab > -190, np.minimum(yb + .12 + COIN_BOSSE(np.maximum(ab, A_BF)), lin(k1)), lin(k1) - CREUX1(np.minimum(ab, -187))); y2 = np.where(ab > -190, np.minimum(yb, lin(k2)), lin(k2) - CREUX2(np.minimum(ab, -187)))
    V3b, V4b = np.stack([Bb[:, 0] + k1 * dx, y1, ab], 1), np.stack([Bb[:, 0] + k2 * dx, y2, ab], 1)
    V4 = np.r_[V4h, V4n, V4b]; V3 = .5 * (B + V4); V3[:nh] = V3h; V3[nh + nn:] = V3b
    u = np.linspace(0, 1, nn + 2)[1:-1]
    # prolongement au-dela du bord : droit devant l'aile, ou retour de l'autre cote du pli
    E = np.empty_like(P); g = np.r_[~pl, np.ones(nn, bool), q]; ed = P - V4; ed[:nh, 0] = np.where(pl, ed[:nh, 0], 1); ed[:nh, 1] = np.where(pl, ed[:nh, 1], .114); ed[:nh, 2] = np.where(pl, ed[:nh, 2], 0); ed[nh:nh + nn] = en
    E = P + 6 * ed / np.maximum(np.linalg.norm(ed, axis=1, keepdims=True), 1e-9)
    ih = np.nonzero(pl)[0]; ib = nh + nn + (nb - 1 - ih); vh, vb = V4[ih] - P[ih], V4[ib] - P[ib]; E[ih] = P[ih] + 6 * vb / np.linalg.norm(vb, axis=1, keepdims=True); E[ib] = P[ib] + 6 * vh / np.linalg.norm(vh, axis=1, keepdims=True)
    # largeurs d'adouci a chaque sommet
    wB = np.r_[np.minimum(2.2, 1.6 * f), np.interp(u, [0, .5, 1], [2.0, 1.4, 2.4]), np.minimum(3.2, 1.7 * BRIDE_BAS(ab))]; w4 = np.r_[np.where(pl, W_PLI(np.minimum(ah, A_BF)), (np.maximum(W_GORGE(ah), .01) ** -4.0 + (1.34 * ro) ** -4.0) ** -.25), np.interp(u, [0, .5, 1], [5.0, 4.6, 5.5]), np.where(q, np.interp(ab, [-196, -190, -180, -150, -140, -134], [3.0, 5.0, 6.0, 6.0, 5.5, 5.5]), np.interp(ab, [A_BEC, -228, -215, -196], [.4, 1.5, 3.0, 3.0]))]
    c = np.clip((-180 - ah) / 14, 0, 1); c = c * c * (3 - 2 * c); w3 = np.r_[c * np.minimum(3.0, 1.2 * rt) + (1 - c) * .5 * (wB[:nh] + w4[:nh]), .5 * (wB[nh:nh + nn] + w4[nh:nh + nn]), np.minimum(5.0, w4[nh + nn:])]; wp = np.r_[np.where(pl, W_PLI(np.minimum(ah, A_BF)), .0), np.zeros(nn), np.where(q, 0, W_PLI(np.minimum(ab, A_BF)))]
    W = np.stack([np.zeros(len(t)), wB * .5, wB, w3, w4, wp, wp], 1); V = np.stack([A, A2, B, V3, V4, P, E], 1)
    V[0], V[-1] = V[0, 0], V[-1, 0]               # le bec finit en un point
    # grille fine, reguliere, en trois morceaux : seuls le bord (P, E) et le pied du flanc (V4, en haut) ont une cassure au bord de fuite ; le reste passe d'un trait
    bornes = [t[0], A_BF, T_BAS - A_BF, t[-1]]; tt, VV, WW = [], [], []; bas = t >= A_BF - 1e-6
    for i, (p, q_) in enumerate(zip(bornes[:-1], bornes[1:])):
        g_ = np.linspace(p, q_, max(2, int(round((q_ - p) / .1))) + 1); j = np.nonzero((t >= p - 1e-6) & (t <= q_ + 1e-6))[0]; Vj, Wj = V[j].copy(), W[j].copy()
        if i == 1:                                # cote aile, au bord de fuite : le prolongement est droit
            Wj[[0, -1], 5:] = 0; Vj[0, 6] = Vj[0, 5] + (6, .68, 0); Vj[-1, 5] = (xBF, float(AILE_BAS(A_BF)), A_BF); d = Vj[-1, 5] - Vj[-1, 4]; Vj[-1, 6] = Vj[-1, 5] + 6 * d / np.linalg.norm(d)
        V4_, W4_, t4 = (V[:, 4], W[:, 4], t) if i == 0 else (V[bas, 4].copy(), W[bas, 4].copy(), t[bas]); 
        if i: V4_[0] = V[bas][0, 5] - .02 * np.array([1, .114, 0]); W4_[0] = .02
        else: V4_, W4_, t4 = V4_[~bas | (np.abs(t - A_BF) < 1e-6)], W4_[~bas | (np.abs(t - A_BF) < 1e-6)], t4[~bas | (np.abs(t - A_BF) < 1e-6)]
        src = lambda a_: (t4, V4_, W4_) if a_ == 4 else (t[j], Vj[:, a_], Wj[:, a_]) if a_ > 4 else (t, V[:, a_], W[:, a_])
        tt.append(g_); VV.append(np.stack([S.pchip(src(a_)[0], src(a_)[1][:, b_])(g_) for a_ in range(7) for b_ in range(3)], 1).reshape(-1, 7, 3)); WW.append(np.stack([S.pchip(src(a_)[0], src(a_)[2])(g_) for a_ in range(7)], 1))
    d2, d3 = (np.linalg.norm(VV[1][:, k + 1] - VV[1][:, k], axis=1) for k in (2, 3)); mini = lambda a, b: (np.maximum(a, 1e-3) ** -6.0 + np.maximum(b, 1e-3) ** -6.0) ** (-1 / 6); WW[1][:, 3] = mini(WW[1][:, 3], WW[1][:, 2] + .8 * d2); WW[1][:, 4] = mini(WW[1][:, 4], WW[1][:, 2] + .8 * (d2 + d3))      # la fenetre ne s'elargit pas plus vite que .8 po par po
    # nez : lisse les releves le long de la nappe, sans retrecir la courbe (deux passes compensees)
    g_ = tt[1]; ke = np.exp(-.5 * (np.arange(-45, 46) * .1 / LISSE_NEZ) ** 2); ke /= ke.sum(); po = np.clip(np.minimum(g_ + 152, T_BAS + 156 - g_) / 14, 0, 1); po = (po * po * (3 - 2 * po))[:, None]
    for Z in (VV[1].reshape(len(g_), -1), WW[1]):
        G_ = lambda X: np.stack([np.convolve(np.r_[2 * c_[0] - c_[45:0:-1], c_, 2 * c_[-1] - c_[-2:-47:-1]], ke, "valid") for c_ in X.T], 1)
        X = G_(Z); Z += po * (2 * X - G_(X) - Z)
    pj = np.clip(np.minimum(g_ + 168, T_BAS + 168 - g_) / 16, 0, 1); pj = (pj * pj * (3 - 2 * pj))[:, None, None]; VV[1][:, :3] += pj * (_peau(VV[1][:, :3].reshape(-1, 3)).reshape(-1, 3, 3) - VV[1][:, :3])      # bride posee sur la peau ; le poids croit doucement a partir de a -168, ou elle cesse de s'en ecarter
    k = np.arange(-40, 41) * .1; ke = np.exp(-.5 * (k / 1.4) ** 2); ke /= ke.sum(); h = len(k) // 2
    for v, blocs in ((3, (0, 1, 2)), (4, (0,)), (4, (1, 2))):      # adoucit les epaules le long de la nappe (pas les bords)
        X = np.concatenate([VV[i][(n_ > 0):, v] for n_, i in enumerate(blocs)]); P5 = np.concatenate([VV[i][(n_ > 0):, 5] for n_, i in enumerate(blocs)]); Y = np.r_[2 * X[0] - X[h:0:-1], X, 2 * X[-1] - X[-2:-h - 2:-1]]; po = np.clip(np.linalg.norm(P5 - X, axis=1) / 2 - .15, 0, 1)[:, None]; X = X + po * (np.stack([np.convolve(Y[:, c_], ke, "valid") for c_ in range(3)], 1) - X); o = 0
        for i in blocs: n = len(tt[i]); VV[i][:, v] = X[o:o + n]; o += n - 1
    _TAB = dict(t=tt, V=VV, W=WW, T_BAS=T_BAS); return _TAB


def t_bas(a):
    """station du dessous au bras a."""
    return _table()["T_BAS"] - np.asarray(a, float)


def _sections(t, cote=0):
    """sommets et largeurs interpoles aux stations t (cubique). cote : au bord de fuite exact, 1 prend le cote de l'aile."""
    K = _table(); t = np.asarray(t, float); V = np.empty(t.shape + (7, 3)); W = np.empty(t.shape + (7,)); b = [K["t"][0][-1], K["t"][1][-1]]; z = np.where(t < b[0] - (1e-9 if cote else -1e-9), 0, np.where(t <= b[1] + (1e-9 if cote else -1e-9), 1, 2))
    for i in range(3):
        m = z == i
        if not m.any(): continue
        g = K["t"][i]; u = np.clip((t[m] - g[0]) / (g[1] - g[0]), 0, len(g) - 1.000001); j = u.astype(int); r = u - j; n = len(g); w = [-.5 * r + r * r - .5 * r ** 3, 1 - 2.5 * r * r + 1.5 * r ** 3, .5 * r + 2 * r * r - 1.5 * r ** 3, -.5 * r * r + .5 * r ** 3]
        for D, X in ((V, K["V"][i]), (W, K["W"][i])):
            g0, g1 = 2 * X[0] - X[1], 2 * X[-1] - X[-2]; Y = np.concatenate([g0[None], X, g1[None]]); D[m] = sum(w[c].reshape((-1,) + (1,) * (X.ndim - 1)) * Y[j + c] for c in range(4))
    return V, np.maximum(W, 0)


def nappe(t, s, cote=0):
    """points de la face exterieure, cote gauche : t et s de meme forme. La largeur d'adouci varie doucement (cubique monotone) d'un sommet a l'autre : la normale tourne regulierement."""
    t, s = np.broadcast_arrays(np.asarray(t, float), np.asarray(s, float)); fo = t.shape; t = t.ravel(); s = s.ravel(); V, W = _sections(t, cote); n = len(t); r = np.arange(n); L = np.maximum(np.linalg.norm(np.diff(V, axis=1), axis=2), 1e-6); C = np.concatenate([np.zeros((n, 1)), np.cumsum(L, 1)], 1)
    j = np.clip(s.astype(int), 0, 5); u = s - j; x = C[r, j] + u * L[r, j]; a = np.diff(W, axis=1) / L; ok = a[:, :-1] * a[:, 1:] > 0; w1, w2 = 2 * L[:, 1:] + L[:, :-1], L[:, 1:] + 2 * L[:, :-1]; m = np.zeros((n, 7)); m[:, 0] = a[:, 0]; m[:, 1:-1] = np.where(ok, (w1 + w2) / (w1 / np.where(ok, a[:, :-1], 1) + w2 / np.where(ok, a[:, 1:], 1)), 0); aile = W[:, 5] < .01; m[aile, 4] = 0
    w = W[r, j] * (1 + 2 * u) * (1 - u) ** 2 + W[r, j + 1] * u * u * (3 - 2 * u) + L[r, j] * u * (1 - u) * (m[r, j] * (1 - u) - m[r, j + 1] * u); d0 = np.minimum(.5 * W[:, 4] / L[:, 4], .7); v = np.clip((u - d0) / (1 - d0), 0, 1); w = np.where(aile & (j == 4), W[:, 4] * (1 - v * v * (3 - 2 * v)), w)      # cote aile : largeur constante tant que la fenetre couvre le creux du conge
    w = np.maximum(w, 1e-4); x2 = np.maximum(2 * x, 1e-4); K = _table(); nz = np.clip(np.minimum(t + 152, K["T_BAS"] + 152 - t) / 12, 0, 1); nz = nz * nz * (3 - 2 * nz); w = np.minimum(w, x2) * (1 - nz) + nz * np.minimum((w ** -4.0 + x2 ** -4.0) ** -.25, np.minimum(w, x2))      # la fenetre ne deborde pas du bord ; au nez elle y tend sans cassure de courbure
    I = np.concatenate([np.zeros((n, 1, 3)), np.cumsum(L[..., None] * (V[:, :-1] + V[:, 1:]) / 2, 1)], 1)
    def prim(y):
        k = np.clip((C[:, 1:] < y[:, None]).sum(1), 0, 5); d = y - C[r, k]; return I[r, k] + d[:, None] * V[r, k] + (d ** 2 / (2 * L[r, k]))[:, None] * (V[r, k + 1] - V[r, k])
    return ((prim(x + w / 2) - prim(x - w / 2)) / w[:, None]).reshape(fo + (3,))


def longueurs(t, cote=0):
    """abscisses curvilignes des sommets de la section (n, 7)."""
    V, _ = _sections(t, cote); L = np.linalg.norm(np.diff(V, axis=1), axis=2); return np.concatenate([np.zeros((len(V), 1)), np.cumsum(L, 1)], 1)


def normale(t, s, cote=0, dt=.04, ds=.004):
    """normale sortante (differences centrees, decentrees aux bouts)."""
    t, s = np.broadcast_arrays(np.asarray(t, float), np.asarray(s, float)); K = _table(); z = [K["t"][0][-1], K["t"][1][-1]]; lo, hi = np.full(t.shape, K["t"][0][0]), np.full(t.shape, K["t"][2][-1])
    m0 = (t < z[0] - 1e-9) | ((np.abs(t - z[0]) <= 1e-9) & (not cote)); m2 = (t > z[1] + 1e-9) | ((np.abs(t - z[1]) <= 1e-9) & (not cote)); hi = np.where(m0, z[0], hi); lo = np.where(m2, z[1], lo); mi = ~m0 & ~m2; lo = np.where(mi, z[0], lo); hi = np.where(mi, z[1], hi)
    U = nappe(np.minimum(t + dt, hi), s, cote) - nappe(np.maximum(t - dt, lo), s, cote); Vv = nappe(t, np.minimum(s + ds, 5.0), cote) - nappe(t, np.maximum(s - ds, 0.0), cote); n = np.cross(U, Vv); return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)


# ------------------------------------------------------------------ outils de maillage
def _regulier(X, n):
    """n + 1 abscisses qui partagent en parts egales la fonction croissante X (valeurs aux abscisses entieres)."""
    return np.interp(np.linspace(X[0], X[-1], n + 1), X, np.arange(len(X)))


def noeuds(t, n, s0=0.0, s1=5.0, angle=1.6, cote=0, fixes=()):
    """n + 1 positions s par station, serrees la ou la section tourne : (len(t), n + 1). angle : pouces valant un radian. fixes : positions s imposees (le noeud le plus proche y va)."""
    t = np.atleast_1d(np.asarray(t, float)); m = 241; f = np.linspace(0, 1, m); s0, s1 = np.broadcast_to(s0, t.shape), np.broadcast_to(s1, t.shape); S_ = s0[:, None] + f * (s1 - s0)[:, None]; T_ = np.broadcast_to(t[:, None], S_.shape); P = nappe(T_, S_, cote); N = normale(T_, S_, cote)
    d = np.linalg.norm(np.diff(P, axis=1), axis=2) + angle * np.arccos(np.clip((N[:, 1:] * N[:, :-1]).sum(2), -1, 1)); d = d / d.sum(1, keepdims=True) + .15 / m
    if len(t) > 3:                                # suite reguliere d'une station a l'autre
        for _ in range(3): d = np.concatenate([d[:1], (d[:-2] + 2 * d[1:-1] + d[2:]) / 4, d[-1:]])
    X = np.concatenate([np.zeros((len(t), 1)), np.cumsum(d, 1)], 1); g = np.stack([_regulier(x, n) for x in X]) / (m - 1); r = s0[:, None] + g * (s1 - s0)[:, None]
    for q in fixes:
        j = int(np.abs(r.mean(0) - q).argmin()); r[:, j] = q
    return r


def s_de_y(t, y, s0=0.0, s1=5.0, cote=0):
    """position s du point de hauteur y dans la section du haut a la station t (tableaux de meme taille)."""
    t, y = np.broadcast_arrays(np.atleast_1d(np.asarray(t, float)), np.atleast_1d(np.asarray(y, float))); g = np.linspace(s0, s1, 401); P = nappe(np.broadcast_to(t[:, None], (len(t), 401)), np.broadcast_to(g, (len(t), 401)), cote)[..., 1]
    return np.array([np.interp(-b, -np.minimum.accumulate(p), g) for p, b in zip(P, y)])


def _facettes(ni, nj, o=0):
    I, J = np.meshgrid(np.arange(ni - 1), np.arange(nj - 1), indexing="ij"); k = lambda i, j: (o + i * nj + j).ravel(); return [tuple(q) for q in np.stack([k(I, J), k(I + 1, J), k(I + 1, J + 1), k(I, J + 1)], 1).tolist()]


def _groupe(t, s, pas=.055):
    """pres de la pointe du bec, fond les colonnes trop serrees (memes positions s) : pas de facette plus fine que pas."""
    t, s = np.broadcast_arrays(np.asarray(t, float), np.asarray(s, float)); s = s.copy(); d = np.linalg.norm(np.diff(nappe(t, s), axis=1), axis=2)
    for i in np.nonzero(d.min(1) < pas)[0]:
        C = np.r_[0, np.cumsum(d[i])]; g = [0]
        for k in range(1, len(C) - 1):
            if C[k] - C[g[-1]] >= pas and C[-1] - C[k] >= pas: g.append(k)
        g = np.array(g + [len(C) - 1]); s[i] = s[i, g[np.abs(C[:, None] - C[None, g]).argmin(1)]]
    return s


def _fond_bec(P, N):
    """l'arete du pli s'efface vers la pointe du bec : normales ramenees a celle de la peau."""
    w = np.clip((A_BEC + 1.2 - P[..., 2]) / 1.2, 0, 1); w = (.6 * w * w * (3 - 2 * w))[..., None]
    if w.max() > 0: N = (1 - w) * N + w * S.normale(S.theta_y(np.array([-17.98]), np.array([A_BEC]), 1), np.array([A_BEC]))[0]; N = N / np.linalg.norm(N, axis=-1, keepdims=True)
    return N


def _sans_plat(t, s, N, cote=0):
    """la ou le plat pose sur l'aile s'annule (devant le bord de fuite, en haut), le bord garde la normale du flanc."""
    t, s = np.asarray(t, float), np.asarray(s, float); q = (t > A_BF - (1e-9 if cote else -1e-9)) & (t < -184) & (s > 3.9)
    if not q.any(): return N
    V, _ = _sections(t[q], cote); w = np.clip((.13 - np.linalg.norm(V[:, 5] - V[:, 4], axis=1)) / .09, 0, 1)[:, None]; N = N.copy(); X = (1 - w) * N[q] + w * normale(t[q], np.full(int(q.sum()), 3.9), cote); N[q] = X / np.linalg.norm(X, axis=1, keepdims=True); return N


def pan(t, s, cote=0, fin="fuselage_ext", P=None):
    """morceau de nappe : grille (stations, positions) -> points, normales, facettes, UV en pouces. P : points deja donnes (normales tirees de la grille)."""
    if P is None:
        t, s = np.broadcast_arrays(np.asarray(t, float), np.asarray(s, float)); P = nappe(t, s, cote); N = _sans_plat(t, s, normale(t, s, cote), cote)
        for i in np.nonzero(np.linalg.norm(N, axis=2).min(1) < .5)[0]:      # rangee reduite a un point (bout du bec) : normale moyenne de la rangee voisine
            v = N[i - 1 if i else 1].mean(0); N[i] = v / np.linalg.norm(v)
        N = _fond_bec(P, N)
    else:
        P = np.asarray(P, float); U, Vv = np.gradient(P, axis=0), np.gradient(P, axis=1); N = np.cross(U, Vv); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
    ni, nj = P.shape[:2]; dv = np.linalg.norm(np.diff(P, axis=1), axis=2); v = np.concatenate([np.zeros((ni, 1)), np.cumsum(dv, 1)], 1); du = np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1); u = np.r_[0, np.cumsum(du)]
    F_ = _facettes(ni, nj); fins = [fin] * len(F_) if isinstance(fin, str) else [fin[f[0] % nj] for f in F_]; return dict(P=P.reshape(-1, 3), N=N.reshape(-1, 3), F=F_, UV=np.stack([np.repeat(u, nj), v.ravel()], 1), fin=fins, TS=None if t is None or cote else np.stack([t.ravel(), s.ravel()], 1))


def _soude(L, tol=.006):
    """met bout a bout des morceaux et soude leurs bords : points communs, coins (normale, UV) gardes par morceau."""
    o = 0; P, N, UV, F_, M = [], [], [], [], []
    for i, b in enumerate(L):
        P.append(b["P"]); N.append(b["N"]); UV.append(b["UV"] + (i * 300.0, 0)); F_ += [tuple(k + o for k in f) for f in b["F"]]; M += b["fin"]; o += len(b["P"])
    assert all(np.isfinite(p).all() and np.isfinite(q).all() for p, q in zip(P, N)), [i for i, p in enumerate(P) if not np.isfinite(p).all()]
    P, N, UV = np.concatenate(P), np.concatenate(N), np.concatenate(UV); id_ = np.arange(len(P)); q = np.floor(P / .5).astype(int); cases = {}
    for k, c in enumerate(map(tuple, q)): cases.setdefault(c, []).append(k)
    for c, l in cases.items():
        v = [k for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1) for k in cases.get((c[0] + dx, c[1] + dy, c[2] + dz), ())]
        if len(v) > 1:
            v = np.array(sorted(v)); D = np.linalg.norm(P[np.array(l)][:, None] - P[v][None], axis=2) < tol
            for k, r in zip(l, D): id_[k] = min(id_[k], v[r].min())
    for _ in range(4): id_ = id_[id_]
    G, C, M2 = [], [], []
    for f, m in zip(F_, M):
        g, c = [], []
        for k in f:
            if not g or (id_[k] != g[-1]): g.append(int(id_[k])); c.append(k)
        if len(g) > 2 and g[0] == g[-1]: g, c = g[:-1], c[:-1]
        if len(set(g)) > 2 and len(set(g)) == len(g): G.append(tuple(g)); C.append(tuple(c)); M2.append(m)
    return P, N, UV, G, C, M2


def _pied_local(ts, X, tours=7):
    """parametres et points de la nappe au pied des points X, en partant de ts."""
    lo, hi = _table()["t"][0][0], _table()["t"][2][-1]; t, s_ = np.clip(ts[:, 0], lo, hi), ts[:, 1].copy()
    for _ in range(tours):
        A_, B_ = np.clip(t - .02, lo, hi), np.clip(t + .02, lo, hi); C_, D_ = np.clip(s_ - .003, 0, 5), np.clip(s_ + .003, 0, 5); P = nappe(t, s_); U = (nappe(B_, s_) - nappe(A_, s_)) / (B_ - A_)[:, None]; V = (nappe(t, D_) - nappe(t, C_)) / (D_ - C_)[:, None]
        d = X - P; a, b, c = (U * U).sum(1), (U * V).sum(1), (V * V).sum(1); u, v = (d * U).sum(1), (d * V).sum(1); de = np.maximum(a * c - b * b, 1e-9); t, s_ = np.clip(t + np.clip((c * u - b * v) / de, -.8, .8), lo, hi), np.clip(s_ + np.clip((a * v - b * u) / de, -.3, .3), 0, 5)
    P = nappe(t, s_); return np.stack([t, s_], 1), P, _fond_bec(P, _sans_plat(t, s_, normale(t, s_)))


def _affine(L, S_, tol=.03, tours=6, maxi=1.8, toln=float(os.environ.get("KARMAN_TOLN", .025))):
    """coupe en deux les aretes dont le milieu s'ecarte de la nappe de plus de tol (ou la normale de toln radians), et les aretes interieures plus longues que maxi (points de controle pour _allege), sans fissure entre triangles ni entre morceaux ; les nouveaux points sont exacts. L : morceaux ; S_ : resultat de _soude."""
    P, N, UV, G, C, M = S_; TS = np.concatenate([b["TS"] if b.get("TS") is not None else np.full((len(b["P"]), 2), np.nan) for b in L])
    if np.isnan(TS).all(): return S_
    TS, P, N, UV = (list(x) for x in (TS, P, N, UV)); tr = []
    for g, c, m in zip(G, C, M):
        if len(g) == 4 and np.linalg.norm(P[g[0]] - P[g[2]]) > np.linalg.norm(P[g[1]] - P[g[3]]): g, c = g[1:] + g[:1], c[1:] + c[:1]
        tr += [((g[0], g[i], g[i + 1]), (c[0], c[i], c[i + 1]), m) for i in range(1, len(g) - 1)]
    for _ in range(tours):
        ar = {}
        for g, c, m in tr:
            for k in range(3): a, b = g[k], g[(k + 1) % 3]; x = (c[k], c[(k + 1) % 3]); ar.setdefault((min(a, b), max(a, b)), []).append(x if a < b else x[::-1])
        cl = list(ar); I = np.array(cl); T2 = np.array(TS); Q = np.array(P); X = .5 * (Q[I[:, 0]] + Q[I[:, 1]]); J = np.array([next((x for x in ar[k] if np.isfinite(T2[x[0], 0] + T2[x[1], 0])), (-1, -1)) for k in cl]); ok = J[:, 0] >= 0; ts = np.zeros((len(cl), 2)); Y, Nn = X.copy(), np.tile((0, 1.0, 0), (len(cl), 1)); ts[ok] = .5 * (T2[J[ok, 0]] + T2[J[ok, 1]]); ts[ok], Y[ok], Nn[ok] = _pied_local(ts[ok], X[ok]); e = ((Y - X) * Nn).sum(1); faux = np.linalg.norm(Y - X - e[:, None] * Nn, axis=1) > .03; e[faux] = 0; long_ = np.linalg.norm(Q[I[:, 0]] - Q[I[:, 1]], axis=1); mil = {}; N2 = np.array(N); w = N2[J[:, 0]] + N2[J[:, 1]]; w /= np.maximum(np.linalg.norm(w, axis=1, keepdims=True), 1e-9); Nn[faux & ok] = w[faux & ok]; en = np.where(ok, np.linalg.norm(w - Nn, axis=1), 0); XN = X + e[:, None] * Nn      # faux : pied non trouve, on garde le milieu
        for i in np.nonzero(ok & np.array([len(ar[k]) == 1 for k in cl]) & (T2[J].max(1)[:, 1] < 1e-6) & (X[:, 2] > -229.5))[0]:      # bord pose sur la peau : le nouveau point va sur sa courbe (parametres du milieu)
            q = .5 * (T2[J[i, 0]] + T2[J[i, 1]]); y = nappe(q[:1], q[1:])[0]; d_ = float(np.linalg.norm(y - X[i]))
            if TOL_BORD < d_ < .2: XN[i], e[i], ts[i] = y, 9.0, q; Nn[i] = normale(q[:1], q[1:])[0]
        libre = np.array([len(ar[k]) == 2 and ar[k][0] == ar[k][1] for k in cl]) & ok; cout = np.array([.022 if len(ar[k]) == 1 else .008 if len(ar[k]) == 2 and ar[k][0] != ar[k][1] else tol for k in cl])      # ni bord ni couture ; corde admise : bords, coutures, interieur
        for i in np.nonzero(((np.abs(e) > cout) & (long_ > .12) & np.isfinite(e)) | (libre & (long_ > maxi)) | (libre & (en > toln) & (long_ > .25)))[0]:
            r_ = {}
            for ca, cb in ar[cl[i]]:
                if (ca, cb) in r_: continue
                r_[ca, cb] = len(P); P.append(XN[i]); UV.append(.5 * (UV[ca] + UV[cb])); fini = np.isfinite(TS[ca][0] + TS[cb][0]); TS.append(ts[i] if fini else np.array([np.nan, np.nan])); w = N[ca] + N[cb]; N.append(Nn[i] if fini else w / np.linalg.norm(w))
            mil[cl[i]] = (min(r_.values()), r_)
        if not mil: break
        T3 = []
        for g, c, m in tr:
            q = []
            for k in range(3):
                a, b = g[k], g[(k + 1) % 3]; z = mil.get((min(a, b), max(a, b))); x = (c[k], c[(k + 1) % 3]); q.append(None if z is None else (z[0], z[1][x if a < b else x[::-1]]))
            n = sum(x is not None for x in q)
            if n == 0: T3.append((g, c, m)); continue
            v = list(zip(g, c)); faire = lambda *t: T3.append((tuple(x[0] for x in t), tuple(x[1] for x in t), m))
            if n == 3: faire(v[0], q[0], q[2]); faire(q[0], v[1], q[1]); faire(q[2], q[1], v[2]); faire(q[0], q[1], q[2])
            elif n == 1: k = next(k for k in range(3) if q[k]); faire(v[k], q[k], v[(k + 2) % 3]); faire(q[k], v[(k + 1) % 3], v[(k + 2) % 3])
            else:
                k = next(k for k in range(3) if q[k] is None); u, w, o = v[k], v[(k + 1) % 3], v[(k + 2) % 3]; m1, m2 = q[(k + 1) % 3], q[(k + 2) % 3]; faire(o, m2, m1)      # arete (u, w) entiere ; m1 sur (w, o), m2 sur (o, u)
                if np.linalg.norm(P[u[0]] - P[m1[0]]) < np.linalg.norm(P[w[0]] - P[m2[0]]): faire(u, w, m1); faire(u, m1, m2)
                else: faire(u, w, m2); faire(w, m1, m2)
        tr = T3
    _affine.TS = np.array(TS); return np.array(P), np.array(N), np.array(UV), [g for g, _, _ in tr], [c for _, c, _ in tr], [m for _, _, m in tr]


_EV = {}


def _allege(Q, N, G, tol=.03, haut=None, forme=.12, reg=None, nor=None, nc=None, tolb=None, seuls=None):
    """allege une nappe en retirant des points un par un, le moins utile d'abord ; les positions ne bougent pas. Chaque point retire reste un point de controle : sa distance a la nappe allegee ne depasse jamais tol
    (haut : limite plus serree du cote de la normale ; nor : ecart admis sur la normale interpolee, en radians, avec les normales de coin nc(point, region)). reg : region de chaque face, les coutures entre regions sont gardees.
    tolb : autorise a retirer les points du bord alignes a tolb pres ; seuls : points qu'on a le droit de retirer. Rend les triangles et leurs regions."""
    if os.environ.get("KARMAN_BRUT") and seuls is None and nor: return [t for g in G for t in ((g[0], g[i], g[i + 1]) for i in range(1, len(g) - 1))], [z for g, z in zip(G, reg) for _ in range(1, len(g) - 1)]      # essai : sans allegement
    tr, rg = [], []
    for n_g, g in enumerate(G):
        k = [(g[0], g[i], g[i + 1]) for i in range(1, len(g) - 1)]
        if len(g) == 4 and np.linalg.norm(Q[g[0]] - Q[g[2]]) > np.linalg.norm(Q[g[1]] - Q[g[3]]): k = [(g[1], g[2], g[3]), (g[1], g[3], g[0])]
        tr += k; rg += [None if reg is None else reg[n_g]] * len(k)
    vit = dict(enumerate(tr)); rg = dict(enumerate(rg)); porte = {i: [] for i in vit}; et = {}; pb = {}; suiv = len(tr); ver = {}
    for i, t in vit.items():
        for v in t: et.setdefault(v, set()).add(i)

    def essai(v):
        E = et[v]
        if len({rg[i] for i in E}) > 1: return None
        d = {}
        for i in E: t = vit[i]; k = t.index(v); d[t[(k + 1) % 3]] = t[(k + 2) % 3]
        deb = set(d) - set(d.values()); r = [next(iter(deb or d))]
        if deb and (tolb is None or len(deb) > 1): return None
        while r[-1] in d and d[r[-1]] != r[0] and len(r) <= len(d): r.append(d[r[-1]])
        m = len(r)
        if m != len(d) + bool(deb) or m < 3 or m > 11: return None
        R_ = Q[r]
        if deb:                                   # bord : v et les points deja retires restent pres du nouveau segment
            X = Q[[v] + pb.get((r[-1], v), []) + pb.get((v, r[0]), [])]; w = R_[0] - R_[-1]; u = np.clip((X - R_[-1]) @ w / max(w @ w, 1e-12), 0, 1)
            if np.linalg.norm(X - R_[-1] - u[:, None] * w, axis=1).max() > tolb: return None
        if m not in _EV: _EV[m] = tuple(np.array([[f(o, i) % m for i in range(1, m - 1)] for o in range(m)]) for f in (lambda o, i: o, lambda o, i: o + i, lambda o, i: o + i + 1))
        IA, IB, IC = _EV[m]; A, B, C = R_[IA], R_[IB], R_[IC]; E1, E2 = B - A, C - A; X = np.cross(E1, E2); l = np.sqrt((X * X).sum(2)); e2 = np.maximum(np.maximum((E1 * E1).sum(2), (E2 * E2).sum(2)), ((C - B) ** 2).sum(2)); fi = (l / np.maximum(e2, 1e-12)).min(1); U = X / np.maximum(l, 1e-12)[..., None]
        ok = np.nonzero((l.min(1) > 1e-6) & (fi > forme) & ((U @ N[v]).min(1) > (.9 if nor and nor < .3 else .5)))[0]
        if not len(ok): return None
        S_ = [v] + [p for i in E for p in porte[i]]; A, U, l = A[ok], U[ok], l[ok, :, None]; D = Q[S_][None, None] - A[:, :, None]; h = np.einsum("otkj,otj->otk", D, U); wc, wb = np.einsum("otkj,otj->otk", D, np.cross(U, E1[ok]) / l), np.einsum("otkj,otj->otk", D, np.cross(E2[ok], U) / l); wa = 1 - wb - wc
        j = np.minimum(np.minimum(wa, wb), wc).argmax(1); pr = lambda Z: np.take_along_axis(Z, j[:, None], 1)[:, 0]; hh = pr(h); c = np.abs(hh).max(1) / tol; bon = c <= 1
        if haut: bon &= -hh.min(1) <= haut
        if nor:
            Nr = N[r] if nc is None else np.array([nc(k, rg[next(iter(E))]) for k in r]); o_ = np.arange(len(ok))[:, None]; nx = sum(pr(w)[..., None] * Nr[I[ok]][o_, j] for w, I in ((wa, IA), (wb, IB), (wc, IC))); dn = np.linalg.norm(nx / np.maximum(np.linalg.norm(nx, axis=2, keepdims=True), 1e-9) - N[S_], axis=2).max(1); bon &= dn <= nor; c = np.maximum(c, dn / nor)
        for q in sorted(np.nonzero(bon)[0], key=lambda q: c[q] - .4 * min(fi[ok[q]], .5)):
            o = ok[q]; neuves = [(r[o], r[(o + i) % m]) for i in range(2, m - 1)] + ([(r[0], r[-1])] if deb else [])
            if not any((et[a] & et[b]) - E for a, b in neuves): return float(c[q]) - .2 * min(fi[o], .5), [(r[IA[o, i]], r[IB[o, i]], r[IC[o, i]]) for i in range(m - 2)], S_, j[q], (r[-1], r[0]) if deb else None
        return None
    tas = []
    for v in (et if seuls is None else seuls):
        e = essai(v)
        if e: heapq.heappush(tas, (e[0], v, 0, e))
    while tas:
        _, v, w, e = heapq.heappop(tas)
        if v not in et or ver.get(v, 0) != w: continue
        _, T3, S_, j, bd = e; E = list(et[v]); z = rg[E[0]]
        if bd: pb[bd] = [v] + pb.pop((bd[0], v), []) + pb.pop((v, bd[1]), [])
        for i in E:
            for k in vit[i]: et[k].discard(i)
            del vit[i], rg[i], porte[i]
        del et[v]; tours = {k for t in T3 for k in t}
        for n_t, t in enumerate(T3):
            vit[suiv] = t; rg[suiv] = z; porte[suiv] = [S_[k] for k in np.nonzero(j == n_t)[0]]
            for k in t: et[k].add(suiv)
            suiv += 1
        for k in tours:
            ver[k] = ver.get(k, 0) + 1
            if seuls is None or k in seuls:
                e = essai(k)
                if e: heapq.heappush(tas, (e[0], k, ver[k], e))
    return list(vit.values()), [rg[i] for i in vit]


def coque(nom, L, sg=1, ep=EP, b=.02, fin_dos="composite_blanc", fin_chant="fuselage_ext", dos=None, tol=float(os.environ.get("KARMAN_TD", .12)), vif=False, vue=.02, nor=NOR, enf=.03, tolb=.010, rangs=False, sans_dos=False):
    """rangs : la face vue garde ses quadrangles en rangs reguliers et ses normales exactes, sans allegement au hasard. sans_dos : la face contre l'avion n'est pas modelisee, les chants restent.
    panneau mince ferme : face exterieure donnee par des morceaux de nappe soudes, dos a l'epaisseur ep (allege a tol pres), face vue allegee a vue pres (normales exactes gardees aux points), chants, petit biseau du cote visible (vif : sans biseau). sg = -1 : miroir a droite."""
    P, N, UV, G, C, M = _soude(L) if vif or rangs else _affine(L, _soude(L)); us = np.unique(np.concatenate([np.array(g) for g in G])); re_ = -np.ones(len(P), int); re_[us] = np.arange(len(us)); G = [tuple(int(re_[k]) for k in g) for g in G]; Q = P[us]; n = len(us)
    Nm = np.zeros((n, 3)); np.add.at(Nm, np.concatenate([np.array(g) for g in G]), N[np.concatenate([np.array(c) for c in C])]); nu = np.maximum(np.linalg.norm(Nm, axis=1, keepdims=True), 1e-9); Nm /= nu
    G0, C0 = G, C; bord_ = lambda G: (lambda ar: [e for e in ar if (e[1], e[0]) not in ar])({(g[k], g[(k + 1) % len(g)]) for g in G for k in range(len(g))})
    if rangs: G1 = G
    elif not vif:                                 # bord, puis face vue : normales exactes gardees, moins de points la ou la nappe est presque plate
        ou = {}; reg = [(int(UV[c[0], 0] // 300), m) for c, m in zip(C, M)]; nc = lambda k, z: N[ou[k, z[0]]]
        for g, c, z in zip(G, C, reg):
            for k, q in zip(g, c): ou.setdefault((k, z[0]), q)
        G1, reg = _allege(Q, Nm, G, .015, None, .02, reg, .03, nc, tolb, {k for e in bord_(G) for k in e}); E_ = np.array(bord_(G1)); iv = np.setdiff1d(np.unique(np.concatenate([np.array(g) for g in G1])), E_.ravel()); w = Q[E_[:, 1]] - Q[E_[:, 0]]; l2 = np.maximum((w * w).sum(1), 1e-12); pres = set()
        for bl in np.array_split(iv, len(iv) // 300 + 1): R_ = Q[bl][:, None] - Q[E_[:, 0]][None]; pres |= set(bl[np.linalg.norm(R_ - np.clip((R_ * w).sum(2) / l2, 0, 1)[..., None] * w, axis=2).min(1) < 3 * b].tolist())
        if pres: G1, reg = _allege(Q, Nm, G1, .05, None, .004, reg, .6, nc, None, pres)      # points interieurs serres contre le bord : ils feraient des plis sous le biseau
        G, reg = _allege(Q, Nm, G1, vue, None, .015, reg, nor, nc); C = [tuple(ou[k, z[0]] for k in t) for t, z in zip(G, reg)]; M = [z[1] for z in reg]
    bo = bord_(G); suiv = {}
    for a_, b_ in bo: suiv.setdefault(a_, []).append(b_)
    boucles = []; reste = set(bo)
    while reste:
        a_, b_ = next(iter(reste)); B = [a_]; reste.discard((a_, b_))
        while b_ != B[0]:
            B.append(b_); c_ = next(x for x in suiv[b_] if (b_, x) in reste); reste.discard((b_, c_)); b_ = c_
        boucles.append(np.array(B))
    dep = np.zeros((n, 3)); inf = []
    for B in boucles:
        X = Q[B]; Nb = Nm[B]; d = np.roll(X, -1, 0) - X; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); o1 = np.cross(d, Nb); o1 /= np.maximum(np.linalg.norm(o1, axis=1, keepdims=True), 1e-9); o0 = np.cross(np.roll(d, 1, 0), Nb); o0 /= np.maximum(np.linalg.norm(o0, axis=1, keepdims=True), 1e-9); m = o0 + o1; m /= np.maximum(np.linalg.norm(m, axis=1, keepdims=True), 1e-9); k = np.maximum((m * o1).sum(1), .5); dep[B] = -b * m / k[:, None]; inf.append((B, X, Nb, o0, o1))
    if vif: dep[:] = 0
    dos_ = np.zeros((n, 3)); iv = np.setdiff1d(np.arange(n), np.concatenate(boucles))
    if not vif and len(iv):                       # points interieurs serres contre le bord : repousses vers l'interieur, pour que le biseau ne les depasse jamais
        S0, O_ = np.concatenate([i[1] for i in inf]), np.concatenate([i[4] for i in inf]); w = np.concatenate([np.roll(i[1], -1, 0) for i in inf]) - S0; l2 = np.maximum((w * w).sum(1), 1e-12)
        for bl in np.array_split(iv, len(iv) // 300 + 1):
            R_ = Q[bl][:, None] - S0[None]; D = R_ - np.clip((R_ * w).sum(2) / l2, 0, 1)[..., None] * w; h = np.linalg.norm(D, axis=2); k = h.argmin(1); r = np.arange(len(bl)); q = h[r, k] < 3 * b; d = np.maximum(-(D[r, k] * O_[k]).sum(1)[q], -3 * b); e = np.maximum(d, 0)
            dep[bl[q]] = -(1.2 * b + .6 * e - d)[:, None] * O_[k[q]]; dos_[bl[q]] = -(.6 * b + .8 * e - d)[:, None] * O_[k[q]]
    pr = np.full((n, 1), ep if vif or all(b_.get("TS") is None for b_ in L) else ep + enf); pr[np.concatenate(boucles)] = ep                              # le dos s'enfonce un peu loin des bords, pour ne jamais percer la face vue
    if not vif:                                   # aretes vives et petits rayons : le dos ne se croise pas lui-meme
        I = np.array(sorted({(min(g[k], g[(k + 1) % len(g)]), max(g[k], g[(k + 1) % len(g)])) for g in G0 for k in range(len(g))})); dq = Q[I[:, 1]] - Q[I[:, 0]]; ka = ((Nm[I[:, 1]] - Nm[I[:, 0]]) * dq).sum(1) / np.maximum((dq * dq).sum(1), 1e-6); km = np.full(n, 1e-3); np.maximum.at(km, I[:, 0], ka); np.maximum.at(km, I[:, 1], ka); pr = np.minimum(pr, np.maximum(.7 / km, .014)[:, None])
        from mathutils.bvhtree import BVHTree
        ab = BVHTree.FromPolygons(Q.tolist(), [t for g in G for t in ((g[0], g[i], g[i + 1]) for i in range(1, len(g) - 1))])
        for v in range(n):
            h = ab.ray_cast(Vector(Q[v] - .004 * Nm[v]), Vector(-Nm[v]), .4)
            if h[0] is not None and float(np.dot(h[1], Nm[v])) < 0: pr[v] = min(pr[v, 0], max(.4 * (h[3] + .004), .010))
        for B, *_ in inf: dep[B] *= np.minimum(1, .5 * pr[B] / b)      # la ou l'epaisseur s'amincit, le biseau aussi
    V = [Q + dep, Q + dos_ - pr * Nm]; F_ = list(G); K = np.concatenate([np.array(c) for c in C]); NN = [N[K]]; UU = [UV[K]]; MM = list(M); D_ = _allege(Q + dos_ - pr * Nm, Nm, G if vif else G1, tol, None if vif else .03, .06)[0] if not sans_dos else []; ile = {}
    for g, c in zip(G0, C0):                        # chaque morceau de nappe garde son ilot d'UV au dos
        for k, q in zip(g, c): ile.setdefault(k, {})[int(UV[q, 0] // 300)] = UV[q]
    for t in D_:
        com = set.intersection(*[set(ile[k]) for k in t]); z = min(com) if com else None; F_.append((t[2] + n, t[1] + n, t[0] + n)); t = t[::-1]; NN.append(-Nm[list(t)])
        if z is not None: UU.append(np.array([ile[k][z] for k in t]) * (-1, 1) + (-50, 200))
        else:                                     # triangle a cheval sur deux morceaux : projete a plat, a part
            X = Q[list(t)]; e1 = X[1] - X[0]; l1 = np.linalg.norm(e1); e1 /= l1; w = X[2] - X[0]; h1 = float(w @ e1); UU.append(np.array([(0, 0), (l1, 0), (h1, math.sqrt(max(float(w @ w) - h1 * h1, 1e-9)))]) + (-9000 - 8 * len(F_) % 4000, 900))
        MM.append(dos or fin_dos)
    o = 2 * n; nq, uq = [], []
    for h, (B, X, Nb, o0, o1) in enumerate(inf):
        k = len(B); lg = np.r_[0, np.cumsum(np.linalg.norm(np.roll(X, -1, 0) - X, axis=1))]; r1 = B if vif else o + np.arange(k)
        if not vif: V.append(X - np.minimum(b, .5 * pr[B]) * Nb); o += k
        for i in range(k):
            j = (i + 1) % k; e0, e1 = o1[i], o1[i]
            if (o0[j] * o1[j]).sum() > .8: e1 = o0[j] + o1[j]
            if (o0[i] * o1[i]).sum() > .8: e0 = o0[i] + o1[i]
            e0 = e0 / np.linalg.norm(e0); e1 = e1 / np.linalg.norm(e1); w = math.floor(lg[i] / 90) * 100.0; u0, u1 = lg[i] + w, lg[i + 1] + w; z = 500.0 + 10 * h
            for (A_, B_, C_, D2), (na, nb_, nc, nd), (y0, y1), fi in ([] if vif else [((B[j], B[i], r1[i], r1[j]), (Nb[j], Nb[i], e0, e1), (0, b), fin_chant)]) + [((r1[j], r1[i], B[i] + n, B[j] + n), (e1, e0, e0, e1), (b, ep), fin_chant)]:
                F_.append((int(A_), int(B_), int(C_), int(D2))); nq += [na, nb_, nc, nd]; uq += [(u1, z + y0), (u0, z + y0), (u0, z + y1), (u1, z + y1)]; MM.append(fi)
    V, NN, UU = np.concatenate(V), np.concatenate(NN + [np.array(nq)]), np.concatenate(UU + [np.array(uq)]); us = np.unique(np.concatenate([np.array(f) for f in F_])); re_ = -np.ones(len(V), int); re_[us] = np.arange(len(us)); V = V[us]; F_ = [tuple(int(re_[k]) for k in f) for f in F_]
    if nom is None:
        k = np.r_[0, np.cumsum([len(f) for f in F_])]; q = geo.Piece().ajoute(V, F_, [[tuple(u) for u in UU[a:b_]] for a, b_ in zip(k[:-1], k[1:])], MM); return q if sg > 0 else q.T(MIR)
    return _pose(nom, V, F_, NN, UU, MM, sg)


def _pose(nom, V, F_, N, UV, M, sg=1):
    """cree l'objet ; a droite, miroir des points, des normales et du sens des faces."""
    if sg < 0:
        V = V * (-1, 1, 1); N = N * (-1, 1, 1); k = 0; ordre = []
        for f in F_: ordre += list(range(k + len(f) - 1, k - 1, -1)); k += len(f)
        N, UV = N[ordre], UV[ordre]; F_ = [f[::-1] for f in F_]
    _MAILLES[nom] = (V, F_); return T._objet(nom, V, F_, N, UV, M)


_MAILLES = {}                                     # carenages deja construits : (points H, faces), pour y asseoir les vis


def assoit(Ms, noms, r=.15):
    """pose des reperes sur le maillage fini des pieces nommees : plan moyen de neuf points pris a r autour, au niveau du plus haut, pour qu'aucune tete ne soit noyee ni ne flotte."""
    from mathutils.bvhtree import BVHTree
    V, F_, o = [], [], 0
    for n in noms:
        if n in _MAILLES: v, f = _MAILLES[n]; V.append(v); F_ += [tuple(k + o for k in g) for g in f]; o += len(v)
    if not V: return Ms
    ab = BVHTree.FromPolygons(np.concatenate(V).tolist(), F_); R_ = []; c = np.arange(8) * PI / 4; XY = np.r_[[(0.0, 0.0)], r * np.stack([np.cos(c), np.sin(c)], 1)]
    for M in Ms:
        M = np.array(M, float); q, ex, ey, ez = M[:3, 3], M[:3, 0], M[:3, 1], M[:3, 2]; Z = []
        for x, y in XY:
            h = ab.ray_cast(Vector(q + x * ex + y * ey + .25 * ez), Vector(-ez), .5)
            if h[0] is not None and float(np.dot(h[1], ez)) > .3: Z.append((x, y, .25 - h[3]))
        if len(Z) > 4:
            Z = np.array(Z); A_ = np.c_[Z[:, :2], np.ones(len(Z))]; k = np.linalg.lstsq(A_, Z[:, 2], rcond=None)[0]; e = float((Z[:, 2] - A_ @ k).max()); sg = np.sign(np.linalg.det(M[:3, :3])); n = ez - k[0] * ex - k[1] * ey; n /= np.linalg.norm(n); u = ex - (ex @ n) * n; u /= np.linalg.norm(u); M[:3, 3] = q + (k[2] + e) * ez; M[:3, 0], M[:3, 1], M[:3, 2] = u, sg * np.cross(n, u), n
        R_.append(M)
    return R_


# ------------------------------------------------------------------ lignes de coupe
# coupe entre la partie fixe et le coin porte par la porte (cote gauche) : elle suit le bord avant de la porte, puis descend droit au pli [M]
def _ligne_coupe():
    P = np.array([(-195.90, -6.0), (-195.88, -9.0), (-195.83, -12.0), (-195.80, -14.0), (-195.84, -15.2), (-195.98, -16.2), (-196.24, -17.05), (-196.62, -17.62), (-197.15, -18.02), (-197.85, -18.30), (-199.0, -18.50)]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; g = np.linspace(0, L[-1], 120); Q = np.stack([S.lisse(L, P[:, k], pas=.05, sigma=.35)(g) for k in (0, 1)], 1); Q[0], Q[-1] = P[0], P[-1]
    return np.concatenate([Q, [(-199.0, -27.0)]])


Y_COUPE = (-11.6, -12.0, -12.4, -12.95, -14.3, -15.3, -16.1, -16.8, -17.3, -17.7, -18.0, -18.24, -18.38, -18.50, -20.2)      # hauteurs des colonnes du maillage sur la coupe
A_COUPE = -199.0
LEVRE = tab((-199, 3.15), (-201, 3.10), (-204, 2.95), (-207, 2.80), (-210.5, 2.62), (-213, 2.45), (-215.7, 2.22), (-218.3, 2.02), (-221, 1.88), (-221.6, 2.1), (-222.2, 3.1), (-222.8, 4.3), (-223.4, 5.35), (-223.8, 6.0), (-231.23, 6.0))      # largeur du retour du coin sous le pli, mesuree depuis le milieu de l'arrondi sur F-HAHF, porte ouverte, jusque vers a -221 (ref/levre_bout.py) [M] ; derriere, le bas de la porte descend sous le pli : aucune piece fixe ne peut plus passer entre la porte et le coin, qui rejoint donc la peau [D]
A_LEVRE = -231.23                                  # derriere, le coin porte tout le dessous de la pointe
A_FIN_FIXE = -223.3                                # bout de la languette fixe sous le coin [D]


def coupe(e):
    """ligne de coupe decalee de e (e > 0 : cote coin) : fonction y -> a."""
    Q = T.decale(_ligne_coupe(), e, False); return lambda y: np.interp(-np.asarray(y, float), -Q[:, 1], Q[:, 0])


def arcs(t, s, cote=0):
    """longueur developpee depuis le bord pose sur la peau, et longueur totale."""
    t, s = np.broadcast_arrays(np.asarray(t, float), np.asarray(s, float)); C = longueurs(t.ravel(), cote); s_ = s.ravel(); j = np.clip(s_.astype(int), 0, 5); r = np.arange(len(s_)); return (C[r, j] + (s_ - j) * (C[r, j + 1] - C[r, j])).reshape(t.shape), C[:, 5].reshape(t.shape)


def s_de_arc(t, l, cote=0):
    """inverse de arcs."""
    t, l = np.broadcast_arrays(np.asarray(t, float), np.asarray(l, float)); C = longueurs(t.ravel(), cote); return np.array([np.interp(b, c[:6], np.arange(6.0)) for c, b in zip(C, l.ravel())]).reshape(t.shape)


_ZIG = [(0, -1.3), (.12, -1.05), (.35, -.8), (.5, -.8), (.65, -3.2), (.8, -5.2), (.9, -2.4), (1, 0)]          # joint en zigzag du dessous : fraction de largeur depuis le bord interieur, recul [R]
G_ZIG = (0, .05, .11, .18, .27, .35, .5, .575, .65, .73, .8, .9, .96, 1.0)


G_DES = (0, .035, .055, .075, .095, .12, .15, .19, .27, .35, .425, .5, .5375, .575, .6125, .65, .69, .73, .765, .8, .85, .9, .96, 1.0)      # colonnes du panneau du dessous : serrees dans l'arrondi interieur et du cote de l'aile


def zigzag(e, G0=G_ZIG):
    """joint en zigzag decale de e (e > 0 : vers l'arriere), perpendiculairement a ses segments : fractions de largeur des colonnes (celles des sommets suivent les sommets decales) et stations."""
    Z = np.array(_ZIG); x, y = Z[:, 0] * 18.0, Z[:, 1]; p = np.diff(y) / np.diff(x); c = y[:-1] - p * x[:-1] - e * np.sqrt(1 + p * p); X = [x[0] - 1]; G = np.array(G0)
    for k in range(len(p) - 1): X.append(x[k + 1] if abs(p[k + 1] - p[k]) < 1e-6 else (c[k] - c[k + 1]) / (p[k + 1] - p[k])); G[np.abs(G - Z[k + 1, 0]) < 1e-9] = X[-1] / 18.0
    X = np.array(X + [x[-1] + 1]); Y = np.r_[p * X[:-1] + c, p[-1] * X[-1] + c[-1]]; return G, -175.4 + np.interp(G * 18.0, X, Y)


def bas_de_g(a, g):
    """station et position s sur le dessous : bras a, fraction de largeur g (0 bord interieur, 1 bord de l'aile)."""
    t = t_bas(a); g = np.broadcast_to(g, np.shape(t)); L = longueurs(np.ravel(t))[:, 5].reshape(np.shape(t)); return t, s_de_arc(t, L * g)


def s_levre(a, e=0.0):
    """position s du bord du retour du coin, sous le pli ; e : jeu vers l'interieur."""
    t = t_bas(a); L = longueurs(np.ravel(t))[:, 5].reshape(np.shape(t)); return s_de_arc(t, np.maximum(L - LEVRE(np.maximum(a, A_LEVRE)) - e, 0))


# ------------------------------------------------------------------ carenages
BOUT_BEC = (-226.7, -228.2, -229.5, -230.5, -231.2, -231.65, -231.95, -232.13, -232.23, A_BEC)      # stations serrees du bout arrondi
BOUT_COIN = (-226.8, -228.0, -229.0, -229.8, -230.5, -231.1, -231.17, -231.23, -231.5, -231.75, -231.95, -232.13, -232.23, A_BEC)


def stations(t0, t1, n, angle=4.0, m=161):
    """n + 1 stations de t0 a t1, serrees la ou la nappe tourne d'une section a l'autre : pas egaux en (longueur + angle x radians), mesures sur les trois quarts exterieurs de la section."""
    t = np.linspace(t0, t1, m); s_ = np.linspace(.3, 5, 40); A_, B_ = np.meshgrid(t, s_, indexing="ij"); P, N = nappe(A_, B_), normale(A_, B_); d = np.linalg.norm(np.diff(P, axis=0), axis=2) + angle * np.arccos(np.clip((N[1:] * N[:-1]).sum(2), -1, 1)); d = np.percentile(d, 85, axis=1)
    for _ in range(6): d = np.r_[d[0], (d[:-2] + 2 * d[1:-1] + d[2:]) / 4, d[-1]]
    X = np.r_[0, np.cumsum(d)]; return np.interp(np.linspace(0, X[-1], n + 1), X, t)


def carenage_avant(sg):
    """bande superieure en avant du joint, nez et retour dessous, d'un seul tenant."""
    n = 24; K = _table(); T1 = K["T_BAS"]; tj = np.linspace(T1 + 128, T1 + 134.5, 66); th = stations(A_JOINT1 + CREUX, T1 + 128, 66, angle=6.0); sh = noeuds(th, n, angle=5.0)
    aj = nappe(np.repeat(tj[:, None], n + 1, 1), np.broadcast_to(sh[-1], (66, n + 1)))[..., 2]; t1 = np.array([np.interp(-(A_JOINT_NEZ + CREUX), -c, tj) for c in aj.T])      # station ou chaque colonne passe au joint du nez
    tn = np.repeat(th[:, None], n + 1, 1); r = np.clip((th - (T1 + 120)) / 8.0, 0, 1)[:, None]; tn = np.concatenate([tn, t1[None] * .5 + .5 * (T1 + 128) * np.ones((1, n + 1)), t1[None]]); sh = np.concatenate([sh, sh[-1:], sh[-1:]])
    return coque("KARMAN_CARENAGE_AV_" + "GD"[sg < 0], [pan(tn, sh)], sg, rangs=True, sans_dos=True)


def carenage_dessous(sg):
    """panneau du dessous, du joint du nez au joint en zigzag. Rangs de 2 po au milieu : le bord interieur, courbe, se voit de dessous."""
    n = len(G_DES) - 1; K = _table(); T1 = K["T_BAS"]; tj = np.linspace(T1 + 128, T1 + 134.5, 45); g = np.array(G_DES); L = longueurs(tj)[:, 5]; S0 = s_de_arc(np.repeat(tj[:, None], n + 1, 1), L[:, None] * g); aj = nappe(np.repeat(tj[:, None], n + 1, 1), S0)[..., 2]; t0 = np.array([np.interp(-(A_JOINT_NEZ - CREUX), -c, tj) for c in aj.T]); s0 = np.array([np.interp(t, tj, c) for t, c in zip(t0, S0.T)]); gz, z = zigzag(-CREUX, G_DES)
    A_ = [-133.6, -134.3, -135, -136, -137, -138, -139, -140, -141.1, -142.2, -143.6, -145, -146.7, -148.5, -150.4, -152.4, -154.4, -156.4, -158.3, -160.2, -162.1, -164.2, -166.5, -169, -172]; R = np.interp(-np.array(A_), [134, 136, 138, 140, 142.2, 145, 148.5, 152, 156, 160, 164, 168.5, 175.4], [0, .02, .04, .07, .1, .15, .2, .28, .38, .5, .65, .82, 1.0]); A2 = np.array([a + r * (z - (-175.4)) for a, r in zip(A_, R)] + [z]); G2 = g + np.r_[R, 1.0][:, None] * (gz - g)
    t, s_ = bas_de_g(A2, G2); return coque("KARMAN_CARENAGE_DESSOUS_" + "GD"[sg < 0], [pan(np.concatenate([t0[None], .5 * (t0 + t[0])[None], t]), np.concatenate([s0[None], .5 * (s0 + s_[0])[None], s_]))], sg, rangs=True, sans_dos=True)


RHO = np.array([0, .17, .34, .51, 6 / 8.965, .725, .8, .92, 1.0]); A_PLI_G = -190 - 8.965 * RHO[4:]                   # rangees du fondu vers la coupe ; bras correspondants sur le pli


def _pli(t):
    """largeur de la colonne qui borde l'arete (pli ou bord de l'aile) a la station t."""
    t = np.asarray(t, float); a = np.where(t < -170, t, _table()["T_BAS"] - t); return np.where((t < A_BF + .001) | (a < A_BF + .001), .62 * np.maximum(W_PLI(np.clip(a, A_BEC, -196)), .07), .05)


def _ext(t):
    """largeur du conge (cote aile) ou de l'arrondi (pli) le long de l'arete, face du haut."""
    t = np.asarray(t, float); V, W = _sections(t.ravel()); L = longueurs(t.ravel())[:, 5]; a = t.ravel(); e = np.where(a < A_BF + 1e-6, .62 * np.maximum(W_PLI(np.minimum(a, A_BF)), .07), np.linalg.norm(V[:, 5] - V[:, 4], axis=1) + .55 * W[:, 4]); return np.minimum(e, .34 * L).reshape(t.shape)


def _rogne(t):
    """longueur retiree au bord cote aile : devant le bord de fuite, ou le pied du flanc rejoint puis depasse le plan de nervure, le plat finit en biseau. Le bord reste droit (x = X_BORD) puis suit le pied du flanc."""
    t = np.asarray(t, float); a = t.ravel(); q = np.nonzero((a < -186) & (a > -195.6))[0]; r = np.zeros(len(a))
    if len(q):
        A_, inv = np.unique(a[q].round(6), return_inverse=True); V, W = _sections(A_); L = longueurs(A_)[:, 5]; m = np.linalg.norm(V[:, 5] - V[:, 4], axis=1) + .5 * W[:, 4]; g = np.linspace(0, 1, 41); X = nappe(np.repeat(A_[:, None], 41, 1), s_de_arc(np.repeat(A_[:, None], 41, 1), L[:, None] - g * m[:, None]))[..., 0]
        d = X_BORD - X[:, -1]; but = X[:, -1] + .5 * d + np.sqrt((.5 * d) ** 2 + .03 ** 2); f = np.array([np.interp(-c, -np.minimum.accumulate(x), g) for c, x in zip(but, X)]); v = np.clip((A_ + 195.6) / 2.5, 0, 1); r[q] = (f * m * v * v * (3 - 2 * v) * np.clip((-186 - A_) / .8, 0, 1))[inv.ravel()]
    return r.reshape(t.shape)


def rangees(t, H, haut=True):
    """positions s d'une grille : t (rangees, colonnes), H fraction de la longueur developpee entre le bord interieur et le depart de l'arrondi de l'arete ; puis les colonnes de l'arrondi, la derniere sur l'arete."""
    t = np.asarray(t, float); L = longueurs(t.ravel())[:, 5].reshape(t.shape); e = _ext(t) if haut else np.minimum(_pli(t), .3 * L); k = H.shape[1]; f = np.array([.72, .46, .22, 0] if haut else [.68, .34, 0])[k - t.shape[1]:]; r = _rogne(t) if haut else 0 * t; return _groupe(t, s_de_arc(t, np.concatenate([H * (L - e)[:, :k], (L - r)[:, k:] - f * (e - r)[:, k:]], 1)))


def fractions(t, n, angle=1.6):
    """fractions H (n colonnes, 0 a 1) serrees la ou la section tourne, face du haut."""
    t = np.asarray(t, float); e = np.maximum(longueurs(t)[:, 5] - _ext(t), 1e-9); s_ = noeuds(t, n - 1, 0, s_de_arc(t, e), angle=angle); return arcs(np.repeat(t[:, None], n, 1), s_)[0] / e[:, None]


def _bas_arriere(ab):
    """dessous derriere le joint en zigzag : stations et fractions, du zigzag au bord de fuite puis aux bras ab. La derniere colonne double le bord : les autres sont un peu serrees, le joint en tient compte."""
    G = np.array(G_ZIG); gz, z = zigzag(CREUX); z = np.r_[z, [z[-1]] * 3]; R = np.array([0, .12, .26, .42, .6, .8, .91, 1.0]); A2 = np.concatenate([np.array([z + r * (A_BF - z) for r in R]), np.repeat(np.asarray(ab, float)[:, None], len(z), 1)]); return t_bas(A2), np.concatenate([gz / (1 - .05 / 18.4) + R[:, None] * (G - gz / (1 - .05 / 18.4)), np.repeat(G[None], len(ab), 0)])


def section_mur(a):
    """partie fixe derriere la coupe, cote gauche : (K0 haut de la bande noire sur la peau, W1 arete haute du mur, W3 bord bas du mur) a chaque bras a. Au bout, les trois lignes se rejoignent en pointe sur la peau."""
    a = np.asarray(a, float); s3 = s_levre(a, .09); W3 = nappe(t_bas(a), s3); u = np.clip((-221.0 - a) / (-221.0 - A_FIN_FIXE), 0, 1); w = u * u * (3 - 2 * u); y0 = Y_BAS_PORTE(a) - .42; y0 = y0 + w * (np.minimum(W3[:, 1] + .24, y0 + .06) - y0); K0 = S.flanc(y0, a, 1, .03)
    x1 = np.interp(a, [-229.3, -226, -220.0, -213, -206, -199.0], [20.0, 21.2, 23.05, 24.3, 24.75, 25.45]); y1 = np.interp(a, [-229.3, -226, -220.0, -213, -206, -199.0], [-20.15, -20.12, -20.05, -19.95, -19.72, -19.32]); y1 = np.maximum(y1 + w * (W3[:, 1] + .17 - y1), W3[:, 1] + .05); W1 = np.stack([np.maximum(np.minimum(x1, W3[:, 0] - .12), S.flanc(y1, a, 1, .045)[:, 0]), y1, a], 1); return K0, W1, W3, s3


def _coin2(P, Q, R_, r, m):
    """arrondi (Bezier) au sommet Q de la ligne P Q R : m + 1 points par station."""
    u = P - Q; v = R_ - Q; lu, lv = np.linalg.norm(u, axis=1, keepdims=True), np.linalg.norm(v, axis=1, keepdims=True); r = np.minimum(r, .45 * np.minimum(lu, lv)); A_ = Q + u / lu * r; B_ = Q + v / lv * r; t = np.linspace(0, 1, m + 1)[None, :, None]; return (1 - t) ** 2 * A_[:, None] + 2 * t * (1 - t) * Q[:, None] + t ** 2 * B_[:, None]


def _haut_coupe(e, y0):
    """derniere rangee du haut, sur la ligne de coupe decalee de e : stations et fractions."""
    c = coupe(e); y = np.array(Y_COUPE); y[-2] = T.decale(_ligne_coupe(), e, False)[-2, 1]; a1 = np.r_[float(c(y0)), c(y), np.full(5, A_COUPE - e)]; s1 = s_de_y(a1[1:-5], y); l = arcs(a1[1:-5], s1)[0]; L = (longueurs(a1)[:, 5] - _ext(a1)); return a1, np.r_[0, l / L[1:-5], 1.0]


def _couture(U, L, tol=.02):
    """recale le bord d'un morceau sur celui du voisin (points communs a mieux que tol)."""
    D = np.linalg.norm(L["P"][:, None] - U["P"][None], axis=2); k = D.argmin(1); m = D[np.arange(len(k)), k] < tol; L["P"][m] = U["P"][k[m]]; return L


def carenage_arriere_g():
    """gauche, derriere le joint : bande jusqu'a la coupe du coin, dessous jusqu'a la queue, et mur fixe sous le seuil."""
    a1, H1 = _haut_coupe(-CREUX, -10.9); n = len(H1); A0 = np.array([A_JOINT1 - CREUX, -177.5, -180.5, -184, -186.2, -187.5, -188.4, -189.2, -190.0]); H0 = fractions(A0, n); r = RHO[1:, None]; t = np.concatenate([np.repeat(A0[:, None], n + 4, 1), -190 + r * (a1 + 190)[None]]); H = np.concatenate([H0, H0[-1:] + r * (H1 - H0[-1])[None]]); U = pan(t[::-1], rangees(t, H)[::-1])
    # dessous, jusqu'a la coupe : la colonne ml tombe au depart de l'arrondi du pied du mur
    a3 = A_PLI_G[1:]; a4 = np.array([-198.965, -199.7, -200.5, -201.3, -202.5, -203.7, -205, -206.5, -208, -209.5, -211, -212.5, -214, -215.4, -216.8, -218.1, -219.7, -221.0, -221.6, -222.2, -222.8, A_FIN_FIXE]); K0, W1, W3, s3 = section_mur(a4); r3 = np.minimum(np.minimum(.34, .25 * np.linalg.norm(W1 - W3, axis=1)), np.interp(a4, [A_FIN_FIXE, -222.2, -221.0], [.03, .06, .3])); C3 = arcs(t_bas(a4), s3)[0]; se = s_de_arc(t_bas(a4), np.maximum(C3 - r3, .5 * C3))
    m = len(G_ZIG); ml = m - 3; t2, G2 = _bas_arriere(a3); L_ = longueurs(t2[-1])[:, 5]; le = arcs(t_bas(a4[:1]), se[:1])[0][0]; s4 = np.stack([noeuds(t_bas(a), ml, 0, e)[0] for a, e in zip(a4, se)]); g4 = arcs(np.full(ml + 1, t_bas(a4[0])), s4[0])[0] / (L_[0] - _pli(t2[-1, :1])[0]); gf = np.r_[g4, g4[-1] + (1 - g4[-1]) * np.array([.5, 1.0])]
    q = ((A_BF - a3) / 2.965)[:, None]; G2[8:] = G2[7] + q * (gf - G2[7]); L1 = _couture(U, pan(t2, rangees(t2, G2, False)))
    # derriere la coupe : dessous, arrondi, mur, bande noire
    P4 = nappe(np.repeat(t_bas(a4)[:, None], ml + 1, 1), s4); B3 = _coin2(P4[:, -1], W3, W1, r3[:, None], 4); B1 = _coin2(W3, W1, K0, .22, 3); mi = .5 * (B3[:, -1] + B1[:, 0]); fi = B1[:, -1][:, None] + np.array([.5, 1.0])[None, :, None] * (K0 - B1[:, -1])[:, None]; Pm = np.concatenate([P4[:, -1:], B3[:, 1:], mi[:, None], B1, fi], 1); k = Pm.shape[1]
    L2 = pan(np.repeat(t_bas(a4)[:, None], ml + 1, 1), s4); L3 = pan(None, None, P=Pm, fin=["fuselage_ext"] * 6 + ["joint_caoutchouc"] * (k - 7)); L3["N"].reshape(len(a4), k, 3)[:, 0] = L2["N"].reshape(len(a4), ml + 1, 3)[:, -1]
    return coque("KARMAN_CARENAGE_AR_G", [U, L1, _couture(L1, L2), L3], 1, rangs=True)


def carenage_coin():
    """coin porte par la porte de cabine : face exterieure et retour sous le pli."""
    a1, H1 = _haut_coupe(CREUX, -10.95); n = len(H1); A3 = np.array([-206.0, -208, -211, -214, -217, -219.7, -221.0, -221.6, -222.2, -222.8, -223.3, -223.8, -225.3, *BOUT_COIN]); H3 = fractions(A3, n); q = np.array([0, .14, .3, .5, .75]); t = np.concatenate([a1 + q[:, None] * (A3[0] - a1)[None], np.repeat(A3[:, None], n + 4, 1)]); H = np.concatenate([H1 + q[:, None] * (H3[0] - H1)[None], H3]); U = pan(t[::-1], rangees(t, H)[::-1])
    ap = np.r_[-199.035 + q * (A3[0] + 199.035), A3]; tb = np.repeat(t_bas(ap)[:, None], 7, 1); L = longueurs(tb[:, 0])[:, 5]; l0 = np.maximum(L - LEVRE(np.maximum(ap, A_LEVRE)), 0); w = L - l0; e = np.minimum(np.minimum(_pli(tb[:, 0]), .3 * L), .6 * w)[:, None]; l = np.concatenate([l0[:, None] + np.array([0, .35, .7, 1.0]) * (w[:, None] - e), L[:, None] - e * np.array([.66, .33, 0])], 1); return coque("KARMAN_COIN_CARENAGE", [U, _couture(U, pan(tb, _groupe(tb, s_de_arc(tb, l))))], 1, fin_dos="interieur_noir", rangs=True)


# ------------------------------------------------------------------ droite : queue fixe et porte a oxygene
OXY = [(-200.70, -15.85), (-206.70, -16.05), (-206.70, -20.72), (-200.70, -21.20)]      # contour de la porte (a, y), cotes gauche en miroir [M]
OXY_BANDE = (-199.0, -208.6)                      # bande de la nappe maillee autour de la porte


def plan_haut(P):
    """(a, y) du flanc du carenage -> plan (v, a), v = longueur depuis le pli."""
    P = np.asarray(P, float); s_ = s_de_y(P[:, 0], P[:, 1]); C, L = arcs(P[:, 0], s_); return np.stack([L - C, P[:, 0]], 1)


def du_plan(Q):
    """plan (v, a) -> (station, s)."""
    Q = np.asarray(Q, float); L = longueurs(Q[:, 1])[:, 5]; return Q[:, 1], s_de_arc(Q[:, 1], np.clip(L - Q[:, 0], 0, L))


def contour_oxy(e=0.0):
    """contour arrondi de la porte a oxygene dans le plan (v, a), decale de e."""
    P = T.serre(np.array(OXY), 1.5, 1.5); Q = plan_haut(P); k = [int(np.linalg.norm(P - p, axis=1).argmin()) for p in np.array(OXY)]; R = np.zeros(len(P)); R[k] = .38; C = T.direct(T.arrondi(Q, R, .12)); return T.decale(C, e) if e else C


def pan_plan(C, trous, maille, fin="fuselage_ext"):
    """morceau de nappe borne par un contour quelconque du plan (v, a)."""
    V, F_, b, _ = T.triangule(C, trous, (maille, maille)); t, s_ = du_plan(V); P, N = nappe(t, s_), normale(t, s_); return dict(P=P, N=N, F=[tuple(int(i) for i in f) for f in F_], UV=V.copy(), fin=[fin] * len(F_), TS=np.stack([np.broadcast_to(t, len(V)), s_], 1))


def carenage_arriere_d():
    """droite, derriere le joint : queue entiere, percee pour la porte a oxygene."""
    n = 15; y1, y2 = (lambda a: np.interp(a, [-206.7, -200.7], [-15.62, -15.42])), (lambda a: np.interp(a, [-206.7, -200.7], [-21.05, -21.62]))
    def rang(A_):                                 # colonnes d'une rangee de la bande : 9 au-dessus de la porte, 4 au droit, 1 au-dessous, puis l'arrondi du pli
        A_ = np.asarray(A_, float); L = longueurs(A_)[:, 5]; e = L - _ext(A_); s1, s2 = s_de_y(A_, y1(A_)), np.minimum(s_de_y(A_, y2(A_)), 4.97); l1, l2 = arcs(A_, s1)[0], np.minimum(arcs(A_, s2)[0], .97 * e); h = arcs(np.repeat(A_[:, None], 10, 1), noeuds(A_, 9, 0, s1, angle=2.5))[0]; return np.concatenate([h, l1[:, None] + (l2 - l1)[:, None] * np.array([.25, .5, .75, 1.0]), e[:, None]], 1) / e[:, None]
    A0 = np.array([A_JOINT1 - CREUX, -178, -181, -184, -186.2, -187.5, -188.4, -189.2, -190, -191.2, -192.8, -194.5, -196, -197.5, OXY_BANDE[0]]); H0 = fractions(A0, n); w = np.array([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, .1, .2, .4, .7, 1])[:, None]; q = w[:, 0] > 0; H0[q] = H0[q] * (1 - w[q]) + w[q] * rang(A0[q]); t0 = np.repeat(A0[:, None], n + 4, 1)
    A3 = np.array([OXY_BANDE[1], -210, -212, -214.5, -217, -219.5, -221.8, -223.8, -225.4, *BOUT_BEC]); H3 = fractions(A3, n); w = np.array([1, .7, .35, .1] + [0] * (len(A3) - 4))[:, None]; q = w[:, 0] > 0; H3[q] = H3[q] * (1 - w[q]) + w[q] * rang(A3[q]); t3 = np.repeat(A3[:, None], n + 4, 1)
    ai = np.linspace(OXY_BANDE[0], OXY_BANDE[1], 6); ti = np.repeat(ai[:, None], n + 4, 1); si = rangees(ti, rang(ai)); hb = lambda t, s_: np.stack([arcs(t, s_)[1] - arcs(t, s_)[0], t], 1); C = np.concatenate([hb(np.full(4, ai[0]), si[0, 9:13]), hb(ai[:-1], si[:-1, 13]), hb(np.full(5, ai[-1]), si[-1, 9:14])[::-1], hb(ai[1:-1], si[1:-1, 9])[::-1]]); Q = pan_plan(C, [contour_oxy(CREUX)], 1.1); ti, si = ti[::-1], si[::-1]
    t2, G2 = _bas_arriere(np.r_[-197.5, ai, A3[1:]]); U0, U1, U2, U3 = pan(t0[::-1], rangees(t0, H0)[::-1]), pan(ti[:, :10], si[:, :10]), pan(ti[:, 13:], si[:, 13:]), pan(t3[::-1], rangees(t3, H3)[::-1]); B = pan(t2, rangees(t2, G2, False))
    for u in (U0, U2, U3): B = _couture(u, B)
    return coque("KARMAN_CARENAGE_AR_D", [U0, _couture(U0, U1), _couture(U0, U2), Q, _couture(U2, _couture(U1, U3)), B], -1, rangs=True)


# ------------------------------------------------------------------ vis
MIR = np.diag([-1.0, 1, 1, 1])


def pied(X):
    """station et position s des points de la nappe les plus proches de X (n, 3), cote gauche."""
    X = np.atleast_2d(np.asarray(X, float)); K = _table(); tt = np.concatenate([K["t"][0][::4], K["t"][1][::4], K["t"][2][::4]]); ss = np.linspace(0, 5, 81); A_, B_ = np.meshgrid(tt, ss, indexing="ij"); P = nappe(A_, B_).reshape(-1, 3); k = np.array([np.linalg.norm(P - x, axis=1).argmin() for x in X]); t, s_ = A_.ravel()[k], B_.ravel()[k]; dt, ds = .6, .06
    for _ in range(7):
        g = np.linspace(-1, 1, 7); U, V = np.meshgrid(g, g, indexing="ij"); T2, S2 = t[:, None] + dt * U.ravel(), np.clip(s_[:, None] + ds * V.ravel(), 0, 5); D = np.linalg.norm(nappe(T2, S2) - X[:, None], axis=2); j = D.argmin(1); r = np.arange(len(t)); t, s_ = T2[r, j], S2[r, j]; dt *= .4; ds *= .4
    return t, s_


def reperes(t, s_, sg=1, h=0.0, angle=None):
    """reperes 4x4 sur la nappe : Z = normale sortante, X tourne d'un angle quelconque (empreinte des vis)."""
    P, N = nappe(t, s_), normale(t, s_); n = len(P); an = (np.arange(n) * 137.5 + 20) % 90 if angle is None else np.full(n, angle); L = []
    for p, q, a in zip(P, N, an):
        M = formes.repere(p + h * q, q, (0, 0, 1)) @ geo.rot("Z", float(a)); L.append(MIR @ M if sg < 0 else M)
    return L


def _tete(V, F_, U, M, base, n, r, z, prof, dec, fin=True):
    """face plane d'une tete de vis (couronne de n points deja en place) percee d'une empreinte cruciforme conique (fin : branches a bords paralleles ; sinon etoile a quatre branches, pour les petites tetes)."""
    l, w = .60 * r, .17 * r; E = np.array([(l, -w), (l, w), (w, w), (w, l), (-w, l), (-w, w), (-l, w), (-l, -w), (-w, -w), (-w, -l), (w, -l), (w, -w)] if fin else [(1.1 * l, 0), (w, w), (0, 1.1 * l), (-w, w), (-1.1 * l, 0), (-w, -w), (0, -1.1 * l), (w, -w)])[::-1]; o = len(V); m = len(E); V += [(x, y, z) for x, y in E] + [(0, 0, z - prof)]; id_ = list(range(base, base + n)) + list(range(o, o + m))
    for f in tessellate_polygon([[Vector((*V[base + i][:2], 0)) for i in range(n)], [Vector((x, y, 0)) for x, y in E]]):
        a, b, c = (V[id_[i]] for i in f); s_ = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(s_) > 1e-12: f = f if s_ > 0 else f[::-1]; F_.append(tuple(id_[i] for i in f)); U.append([(V[id_[i]][0] + dec, V[id_[i]][1]) for i in f]); M.append("visserie")
    for i in range(m): j = (i + 1) % m; F_.append((o + i, o + j, o + m)); U.append([(V[k][0] + dec + 2, V[k][1]) for k in (o + i, o + j, o + m)]); M.append("fond_vis")


def vis_cuvette(r=.25, rt=.150, n=14):
    """vis a tete fraisee dans sa rondelle cuvette, comme sur les photos : rondelle bombee de 0,5 in, tete de 0,3 in a empreinte cruciforme. Tout reste au-dessus de la peinture : le carenage n'est pas perce."""
    c = np.linspace(0, 2 * PI, n, endpoint=False); C = np.stack([np.cos(c), np.sin(c)], 1); V = [(x * r, y * r, -.022) for x, y in C] + [(x * r * .93, y * r * .93, .024) for x, y in C] + [(x * rt, y * rt, .015) for x, y in C]; F_, U, M = [], [], []
    for k in range(2):
        for i in range(n):
            j = (i + 1) % n; f = (k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i); F_.append(f); U.append([V[q][:2] for q in f]); M.append("inox")
    _tete(V, F_, U, M, 2 * n, n, rt, .015, .012, 1.0); return geo.Piece().ajoute(V, F_, U, M)


def rondelles(nom, Ms, r=.25, rt=.150, n=14):
    """rondelles cuvettes des vis apparentes, sombres et mates comme sur N330KT ou chaque vis est un point fonce : un seul rang de faces, le creux vient des normales ; la tete d'acier est posee dessus (tetes_acier)."""
    import rubans as RB
    b = RB.B["passepoil_sombre"]; c = np.linspace(0, 2 * PI, n, endpoint=False); C = np.stack([np.cos(c), np.sin(c), 0 * c], 1); Z = np.array([0, 0, 1.0]); V, F_, N, UV = [], [], [], []
    for q, M in enumerate(Ms):
        M = np.asarray(M, float); R_, p = M[:3, :3], M[:3, 3]; o = len(V); X = np.r_[r * C - .012 * Z, rt * C + .016 * Z]; W = np.r_[.77 * C + .64 * Z, -.42 * C + .91 * Z] @ R_.T; V += list(X @ R_.T + p); uv = np.stack([(X[:, 0] * 5 + 17.0 * q) / b["tuile_mm"], b["v0"] + (b["v1"] - b["v0"]) * (.50 + X[:, 1] * 2 / b["haut_mm"])], 1)
        for i in range(n):
            j = (i + 1) % n; f = (i, j, n + j, n + i); f = f if np.linalg.det(R_) > 0 else f[::-1]; F_.append(tuple(o + k for k in f)); N += [W[k] for k in f]; UV += [uv[k] for k in f]
    return T._objet(nom, np.array(V), F_, np.array(N), np.array(UV), ["bande"] * len(F_))


def tetes_acier(nom, Ms, d=.30, z=.003, n=10):
    """tetes de vis en acier terni, a empreinte cruciforme fine et sombre : un disque et deux traits, normales bombees. La pastille inox de la planche des coutures etait trop claire et sa croix trop noire sur la peinture sombre."""
    import rubans as RB
    A, E = RB.B["charniere"], RB.B["passepoil_sombre"]; V, F_, N, UV = [], [], [], []; g = lambda b, f, X, q: np.stack([(X[:, 0] * 5 + 23.0 * q) / b["tuile_mm"], b["v0"] + (b["v1"] - b["v0"]) * (f + X[:, 1] * 2 / b["haut_mm"])], 1)
    for q, M in enumerate(Ms):
        M = np.asarray(M, float); R_, p = M[:3, :3], M[:3, 3]; t = q * 2.4; c = np.linspace(0, 2 * PI, n, endpoint=False); C = np.stack([np.cos(c), np.sin(c), 0 * c], 1); u, v = np.array([np.cos(t), np.sin(t), 0]), np.array([-np.sin(t), np.cos(t), 0]); l, w = .30 * d, .042 * d
        G = [(np.r_[C * d / 2 + [0, 0, z]], .22 * C + [0, 0, 1], A, .30)] + [(np.array([-a * l - k * w, a * l - k * w, a * l + k * w, -a * l + k * w]) + [0, 0, z + .004], np.tile([0, 0, 1.0], (4, 1)), E, .5) for a, k in ((u, v), (v, -u))]
        for X, W, b, f in G:
            o = len(V); i = list(range(len(X))); W = W / np.linalg.norm(W, axis=1, keepdims=True) @ R_.T; x = g(b, f, X, q); i = i if np.linalg.det(R_) > 0 else i[::-1]; V += list(X @ R_.T + p); F_.append(tuple(o + k for k in i)); N += [W[k] for k in i]; UV += [x[k] for k in i]
    return T._objet(nom, np.array(V), F_, np.array(N), np.array(UV), ["bande"] * len(F_))


def tetes(Ms, d=.30, z=.003):
    """tetes de vis inox en pastilles, de diametre d pouces (le motif de la planche fait 6,4 mm)."""
    import rubans as RB
    b = RB.B["vis_inox"]; c = b["haut_mm"] / 2; h = c * d / 6.4; du, vm, dv = c / b["tuile_mm"], (b["v0"] + b["v1"]) / 2, (b["v1"] - b["v0"]) / 2; V, F_, UV = [], [], []
    for i, M in enumerate(Ms):
        M = np.asarray(M, float); o = len(V); u = (i % b["motifs"] + .5) / b["motifs"]; V += [(M @ (x * h, y * h, z, 1))[:3] for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; f, w = (0, 1, 2, 3), [(u - du, vm - dv), (u + du, vm - dv), (u + du, vm + dv), (u - du, vm + dv)]
        if np.linalg.det(M[:3, :3]) < 0: f, w = f[::-1], w[::-1]
        F_.append(tuple(o + k for k in f)); UV.append(w)
    p = geo.Piece().ajoute(np.array(V), F_, UV, "couture"); p.sens = True; return p


def vis_ras(r=.15, n=10, h=.012):
    """petite vis a tete a peine bombee, empreinte cruciforme ; son bord affleure la peinture."""
    c = np.linspace(0, 2 * PI, n, endpoint=False); V = [(math.cos(t) * r, math.sin(t) * r, .002) for t in c]; F_, U, M = [], [], []; _tete(V, F_, U, M, 0, n, r, h, .009, 0.0, False); return geo.Piece().ajoute(V, F_, U, M)


def _rang_haut(A_):
    """position (a, y) de la rangee de vis de la bande superieure, relevee sur N330KT."""
    A_ = np.asarray(A_, float); return np.interp(A_, [-227.3, -220.7, -214.1, -207.25, -200.4, -193.23, -187.45, -181.68, -175.5, -168.2, -161.7, -155.1, -148.63, -142.04, -135.14], [-17.55, -16.2, -14.95, -14.04, -13.27, -12.66, -12.29, -12.0, -11.71, -11.55, -11.48, -11.47, -11.53, -11.69, -12.04])


VIS_NEZ = [(22.62, -19.10, -124.60), (24.65, -14.45, -128.76)]                                                   # releve [M]
VIS_HAUT_G = [-135.14, -142.04, -148.63, -155.1, -161.7, -168.2, -174.9, -175.7, -181.3, -186.95, -192.6]; VIS_COUPE = [(25.40, -12.97, -195.35), (26.73, -17.09, -195.42), (28.30, -19.84, -198.40), (29.00, -21.34, -198.40)]      # N330KT et N2PD, triangulees [M]
VIS_HAUT_D = [-135.14, -142.04, -148.63, -155.1, -161.7, -168.2, -174.9, -175.7, -181.1, -185.8, -191.45, -193.65, -200.35, -207.2, -214.05, -220.7, -227.3]      # N961PG et N90KJ [M]
VIS_JOINT1 = [(25.95, -13.53, -174.9), (25.95, -13.57, -175.7), (27.4, -17.08, -174.9), (27.4, -17.13, -175.7)]          # colonnes de part et d'autre du joint, au-dessous de la rangee
VIS_COIN = [(-196.45, -12.98), (-202.1, -13.36), (-206.9, -13.99), (-211.7, -14.7), (-216.5, -15.48), (-223.7, -16.75), (-197.6, -16.9), (-200.1, -17.2), (-209.4, -17.45), (-221.0, -17.72), (-199.6, -21.1)]      # (a, y) [M] [R]


def places_bande(sg):
    """vis apparentes de la bande superieure, du nez et des joints : reperes poses sur le carenage fini."""
    X = np.array(VIS_NEZ); t, s_ = pied(X); A_ = np.array(VIS_HAUT_G if sg > 0 else VIS_HAUT_D); y = _rang_haut(A_); t2, s2 = A_, s_de_y(A_, y); Y = np.array(VIS_JOINT1 + (VIS_COUPE if sg > 0 else [])); t3, s3 = Y[:, 2], s_de_y(Y[:, 2], Y[:, 1]); c = "GD"[sg < 0]; return assoit(reperes(np.r_[t, t2, t3], np.r_[s_, s2, s3], sg), ["KARMAN_CARENAGE_AV_" + c, "KARMAN_CARENAGE_AR_" + c], .2)


# rangees du dessous : bord interieur, bord de l'aile, de part et d'autre du joint du nez et du zigzag, queue (bras, fraction de largeur) [R], places arrondies [E]
_DB = [(-133.2, .10), (-136.8, .085), (-141.2, .08), (-148.2, .075), (-154.6, .075), (-160.7, .075), (-166.8, .075), (-171.9, .075), (-180.5, .08), (-186.0, .085), (-191.7, .09), (-198.4, .09)]; _DA = [(-138.4, .955), (-144.8, .955), (-148.9, .955), (-157.0, .955), (-162.8, .955), (-168.6, .955), (-181.5, .95), (-187.5, .945)]
_DQ = [(-205.5, .11), (-212.0, .13), (-218.5, .16), (-224.5, .22)]


def vis_dessous(sg):
    """petites vis affleurantes du dessous."""
    P = list(_DB) + list(_DA) + (list(_DQ) + [(-198.2, .93)] if sg < 0 else list(_DQ[:-1]) + [(-221.7, .19)]); A_, g = np.array(P).T; t, s_ = bas_de_g(A_, g); Z = np.array(_ZIG); G = np.array([.07, .235, .425, .60, .72, .85, .945]); d = np.interp(G, Z[:, 0], Z[:, 1]); pe = np.interp(G + .02, Z[:, 0], Z[:, 1]) - np.interp(G - .02, Z[:, 0], Z[:, 1])
    k = .42 * np.sqrt(1 + np.minimum((pe / (.04 * 18)) ** 2, 1.5)); za = np.r_[-175.4 + d + k, -175.4 + d - k]; t2, s2 = bas_de_g(za, np.r_[G, G]); K = _table(); tn = np.linspace(K["T_BAS"] + 128, K["T_BAS"] + 134.5, 60); G3 = np.array([.12, .32, .55, .78, .93]); tj, sj = [], []
    for g in G3:                                  # deux rangees qui bordent le joint du nez
        s3 = s_de_arc(tn, longueurs(tn)[:, 5] * g); a3 = nappe(tn, s3)[:, 2]
        for e in (.42, -.42): t0 = float(np.interp(-(A_JOINT_NEZ + e), -a3, tn)); tj.append(t0); sj.append(float(np.interp(t0, tn, s3)))
    return tetes_acier("KARMAN_VIS_DESSOUS_" + "GD"[sg < 0], assoit(reperes(np.r_[t, t2, tj], np.r_[s_, s2, sj], sg), ["KARMAN_CARENAGE_%s_%s" % (x, "GD"[sg < 0]) for x in ("AV", "DESSOUS", "AR")]))


# ------------------------------------------------------------------ toles minces
def feuille(G, ep=.05, fin="cadre_porte_gris", dos=None):
    """tole mince fermee portee par une grille de points (ni, nj, 3) ; l'epaisseur va a l'oppose de la normale (rangees x colonnes). fin : une finition, ou une par bande de colonnes."""
    G = np.asarray(G, float); ni, nj = G.shape[:2]; U, V = np.gradient(G, axis=0), np.gradient(G, axis=1); N = np.cross(U, V); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); Q = G - ep * N; P = np.concatenate([G.reshape(-1, 3), Q.reshape(-1, 3)]); n = ni * nj; F_ = _facettes(ni, nj); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1))]; v = np.concatenate([np.zeros((ni, 1)), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2), 1)], 1); UV = np.stack([np.repeat(u, nj), v.ravel()], 1); fc = [fin] * (nj - 1) if isinstance(fin, str) else list(fin); fin = fc[0]; Mf = [fc[f[0] % nj] for f in F_]
    Fa, Ua, M = list(F_), [[tuple(UV[k]) for k in f] for f in F_], list(Mf); Fa += [tuple(k + n for k in f[::-1]) for f in F_]; Ua += [[(UV[k][0] + 60, UV[k][1]) for k in f[::-1]] for f in F_]; M += [dos] * len(F_) if dos else Mf; bord = [(i, 0) for i in range(ni)][::-1] + [(0, j) for j in range(1, nj)] + [(i, nj - 1) for i in range(1, ni)] + [(ni - 1, j) for j in range(nj - 2, 0, -1)]; k = [i * nj + j for i, j in bord]; l = 0.0
    for a, b in zip(k, k[1:] + k[:1]):
        d = float(np.linalg.norm(P[a] - P[b])); Fa.append((b, a, a + n, b + n)); Ua.append([(120 + l + d, 0), (120 + l, 0), (120 + l, ep), (120 + l + d, ep)]); M.append(fin); l += d
    return geo.Piece().ajoute(P, Fa, Ua, M)


def ligne_coupe_vis(e, y):
    """points (station, s) de la ligne de coupe decalee de e aux hauteurs y."""
    y = np.asarray(y, float); a = coupe(e)(y); return a, s_de_y(a, y)


def _interieur(t, s_, d=EP + .015):
    """points juste sous la face interieure du carenage."""
    return nappe(t, s_) - d * normale(t, s_)


Y_BAS_PORTE = lambda a: np.interp(a, [-239.3, -236.4, -232.8, -227.0, -221.7, -215.0, -207.7, -201.0, -195.75], [-19.80, -19.88, -19.92, -19.87, -19.73, -19.46, -19.10, -18.73, -18.42])      # bord bas de la porte de cabine, releve sur son contour (F._CABINE)
PLAQUE_D = lambda a: np.stack([np.interp(a, [-231, -226, -220.5, -213, -206, -199.2], [20.35, 21.7, 23.35, 24.62, 25.05, 25.76]), np.interp(a, [-231, -226, -220.5, -213, -206, -199.2], [-19.72, -19.78, -19.72, -19.58, -19.33, -18.92])], 1)      # arete basse de la bande sous la porte : x lu sur F-HAHF et N960DH, portes ouvertes [M] ; hauteur descendue avec le bord bas de la porte [D]


def _x_plaque(y, a):
    """x de la plaque inclinee qui part du bord bas de la porte."""
    a = np.asarray(a, float); D = PLAQUE_D(a); y0 = Y_BAS_PORTE(a) + .16; x0 = S.flanc(y0, a, 1, .045)[:, 0]; k = np.clip((np.asarray(y, float) - y0) / (D[:, 1] - y0), 0, 1); return x0 + k * (D[:, 0] - x0)


def _fond_coin(A_, W_, trous):
    """plancher du coin : surface reglee entre deux lignes (n, 3) donnees aux memes bras, percee de trous ronds [(bras, fraction, rayon)]."""
    ar = A_[:, 2]; w = np.linalg.norm(W_ - A_, axis=1); f = lambda a, X: np.stack([np.interp(-a, -ar, X[:, k]) for k in range(3)], 1); la = lambda a: np.interp(-a, -ar, w)
    C = np.r_[np.stack([np.zeros(len(ar)), ar], 1), np.stack([w, ar], 1)[::-1]]; H = [np.array(geo.cercle(float(la(np.array([a]))[0]) * k, a, r, 14)) for a, k, r in trous]; V, F_, _, _ = T.triangule(C, H, (3.0, 3.0)); k = (V[:, 0] / la(V[:, 1]))[:, None]; X, Y = f(V[:, 1], A_), f(V[:, 1], W_); P = X + k * (Y - X); e = .05; dx = f(V[:, 1] + e, A_) * (1 - k) + f(V[:, 1] + e, W_) * k - f(V[:, 1] - e, A_) * (1 - k) - f(V[:, 1] - e, W_) * k; N = np.cross(Y - X, dx); N /= np.linalg.norm(N, axis=1, keepdims=True); F_ = [tuple(int(q) for q in t) for t in F_]
    if N[:, 0].mean() > 0: N = -N; F_ = [t[::-1] for t in F_]      # face visible : vers le mur fixe, donc vers l'interieur
    t = F_[0]
    if np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]]) @ N[t[0]] < 0: F_ = [t[::-1] for t in F_]
    return dict(P=P, N=N, F=F_, UV=V.copy(), fin=["interieur_noir"] * len(F_))


def _levre_int(A_, r):
    """points de la face interieure de la levre basse du coin, a r pouces de son bord."""
    tb = t_bas(A_); return _interieur(tb, s_de_arc(tb, np.maximum(longueurs(tb)[:, 5] - LEVRE(A_) + r, .05)), EP + .012)


def _bord_porte(d, h, y0, a1, f):
    """points du bord de la porte de cabine (contour decale de d, h au-dessus de la peau), du bord avant a la hauteur y0 jusqu'au bras a1 sur le bord bas, aux fractions f de cet arc."""
    k, C = F.contour("cabine", d); C = np.r_[C, C[:1]]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; g = np.linspace(0, L[-1], 1600)[:-1]; P = k.point(np.stack([np.interp(g, L, C[:, 0]), np.interp(g, L, C[:, 1])], 1)); c = P[:, 2] > -205; i0 = int(np.where(c & (P[:, 2] > -197), np.abs(P[:, 1] - y0), 9e9).argmin()); i1 = int(np.where(c & (P[:, 1] < -16), np.abs(P[:, 2] - a1), 9e9).argmin()); n = len(P); q = (i1 - i0) % n; pas = 1 if q < n // 2 else -1; q = q if pas > 0 else n - q; I = (i0 + pas * np.arange(q + 1)) % n; X = P[I]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]
    X = np.stack([np.interp(np.asarray(f) * l[-1], l, X[:, c_]) for c_ in range(3)], 1); return X + h * S.normale(S.theta_y(X[:, 1], X[:, 2], 1), X[:, 2])


A_BANDE, A_NERV2 = -199.30, -221.5                # debut et fin de la bande sous la porte ; la petite nervure arriere est a A_NERV2 [M]


def coin_interieur():
    """dessous du coin, entierement noir et mat (en noir satine, le soleil y fait un reflet blanc, vu dans le jeu) [P] F-HAHF (fait 26) : retour cintre de la coupe au bord arrondi de la porte, bande sous ce bord et son pli rabattu sur le plancher (aucun jour entre les deux), plancher perce d'un seul trou de purge a collerette, nervure avant, petite nervure ou finit la bande. Tous les bords entrent dans la coque du carenage et dans la tole de la porte."""
    L = []; dans = EP - .02; C = _ligne_coupe()[:-1]; C = C[C[:, 1] < -14.2]; T_ = np.gradient(C, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); NC = np.stack([T_[:, 1], -T_[:, 0]], 1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; g = np.r_[np.linspace(0, .52, 5), np.linspace(.60, 1, 8)] * l[-1]; C, NC = (np.stack([np.interp(g, l, X[:, k]) for k in (0, 1)], 1) for X in (C, NC)); u = g / l[-1]
    dehors = lambda e, d=dans: (lambda q: _interieur(q[:, 0], s_de_y(q[:, 0], q[:, 1]), d))(C + NC * np.broadcast_to(e, u.shape)[:, None]); B0 = dehors(CREUX + .13, EP + .015); P = dehors(CREUX + .28 + 1.75 * (1 - u) ** .85)      # B0 : bord de la coupe ; P : ligne ou la tole s'accroche, en retrait : le bord noir est la face interieure du carenage [M]
    Q = _bord_porte(-.16, -.02, -15.3, A_BANDE + .10, u); d = PLAQUE_D(np.array([A_BANDE + .1]))[0]; w = np.clip((u - .55) / .45, 0, 1)[:, None] ** 2; m = Q + .5 * (P - Q); m = m + w * ((d[0], d[1], A_BANDE + .1) - m[-1]); L.append(feuille(np.stack([Q, m, P], 1), .05, "noir_mat"))      # retour avant
    for k, t_ in ((10, (.11, .11)), (12, (.09, .20))):      # deux pattes claires au bord du retour [M]
        q = C[k] + NC[k] * (CREUX + .20); n_ = -normale(q[:1], s_de_y(q[:1], q[1:]))[0]; L.append(formes.bloc(formes.rect(2 * t_[0], 2 * t_[1], .05), -.01, .06, .02, "plaque_alu").T(formes.repere(B0[k], n_, B0[min(k + 1, 12)] - B0[k - 1])))
    # bande sous le bord de la porte, son arrondi et son pli de .5 rabattu sur le plancher
    A_ = np.array([A_BANDE, -202, -205, -208, -211.5, -215, -218.5, A_NERV2]); D = PLAQUE_D(A_); y0 = Y_BAS_PORTE(A_) + .16; H0 = S.flanc(y0, A_, 1, -.02); H1 = np.stack([D[:, 0], D[:, 1], A_], 1); tb = t_bas(A_); W_ = _interieur(tb, s_de_arc(tb, np.maximum(longueurs(tb)[:, 5] - LEVRE(A_) + .30, .05)), dans); e0, e1 = H0 - H1, W_ - H1; l0 = np.linalg.norm(e0, axis=1, keepdims=True); e0, e1 = e0 / l0, e1 / np.linalg.norm(e1, axis=1, keepdims=True); r = .10
    L.append(feuille(np.stack([H0, H1 + .5 * l0 * e0, H1 + r * e0, H1 + .29 * r * (e0 + e1), H1 + r * e1, H1 + .52 * e1], 1), .05, "noir_mat"))
    L.append(coque(None, [_fond_coin(H1 + (.02, .0, 0), W_, [(-203.3, .60, .42)])], 1, ep=.045, fin_dos="noir_mat", fin_chant="noir_mat", vif=True))      # plancher
    c = np.array([np.interp(203.3, -A_, X[:, i]) for X in (H1 + (.02, 0, 0), W_) for i in range(3)]).reshape(2, 3); q = c[0] + .60 * (c[1] - c[0]); n_ = np.cross(c[1] - c[0], (0, 0, 1.0)); n_ *= -np.sign(n_[0]); L.append(geo.revolution([(.0, .58), (.035, .55), (.05, .50), (.04, .44), (-.13, .41), (-.13, .46), (-.03, .58)], 22, "noir_mat", ferme=True).T(formes.repere(q, n_, (0, 0, 1.0))))      # collerette du trou de purge
    A2 = np.array([A_NERV2 - .06, -222.0, -222.5, -223.0, -223.35]); y0 = Y_BAS_PORTE(A2) + .16; H2 = S.flanc(y0, A2, 1, -.01); tb = t_bas(A2); L.append(coque(None, [_fond_coin(H2, _interieur(tb, s_de_arc(tb, np.maximum(longueurs(tb)[:, 5] - LEVRE(A2) + .25, .05)), dans), [])], 1, ep=.04, fin_dos="noir_mat", fin_chant="noir_mat", vif=True))
    ar = A_BANDE; w = float(LEVRE(ar)); t = np.full(9, ar); L0 = float(longueurs(np.array([ar]))[0, 5]); s0 = float(s_de_y(np.array([ar]), np.array([-18.62]))[0]); R1 = _interieur(t, np.linspace(s0, float(s_de_arc(np.array([ar]), np.array([L0 - .12]))[0]), 9), dans); tb = np.full(4, float(t_bas(ar))); Lb = float(longueurs(tb[:1])[0, 5]); R2 = _interieur(tb, s_de_arc(tb, Lb - np.linspace(.15, w - .04, 4)), dans); d = PLAQUE_D(np.array([ar]))[0]; C = [tuple(q[:2]) for q in np.r_[R1, R2]] + [(d[0] + .02, d[1] - .02), (float(_x_plaque(np.array([-18.62]), np.array([ar]))[0]) + .03, -18.62)]; C = [q for i, q in enumerate(C) if math.dist(q, C[i - 1]) > .03]; L.append(geo.extrusion(C, ar - .05, ar, fin="noir_mat"))
    L.append(geo.extrusion([tuple(H0[-1][:2] + (.0, -.02)), tuple(H1[-1][:2] + (.03, .02)), tuple(W_[-1][:2]), tuple(W_[-1][:2] + (.12, .10)), tuple(H0[-1][:2] + (.10, .06))], A_NERV2 - .05, A_NERV2, fin="noir_mat"))
    return geo.somme(L)


def rivets_coin():
    """petits rivets du dessous du coin, en decalcomanie : au bord du retour avant et le long du pli de la bande [P] F-HAHF."""
    import rubans as RB
    A_ = np.arange(-200.2, -221.0, -1.68); D = PLAQUE_D(A_); H1 = np.stack([D[:, 0], D[:, 1], A_], 1); tb = t_bas(A_); W_ = _interieur(tb, s_de_arc(tb, np.maximum(longueurs(tb)[:, 5] - LEVRE(A_) + .30, .05)), EP - .02); e = W_ - H1; e /= np.linalg.norm(e, axis=1, keepdims=True); n = np.cross(e, (0, 0, 1.0)); n *= -np.sign(n[:, :1]); R = [(p, q) for p, q in zip(H1 + .32 * e, n)]
    k = np.array([.10, .24, .38, .52, .64, .74, .84]); C = _ligne_coupe()[:-1]; C = C[C[:, 1] < -14.2]; T_ = np.gradient(C, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); NC = np.stack([T_[:, 1], -T_[:, 0]], 1); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; f = lambda u: (lambda c, m: _interieur(c[:, 0] + m[:, 0] * (CREUX + .28 + 1.75 * (1 - u) ** .85), s_de_y(c[:, 0] + m[:, 0] * (CREUX + .28 + 1.75 * (1 - u) ** .85), c[:, 1] + m[:, 1] * (CREUX + .28 + 1.75 * (1 - u) ** .85)), EP - .02))(*(np.stack([np.interp(u * l[-1], l, X[:, i]) for i in (0, 1)], 1) for X in (C, NC)))
    d = PLAQUE_D(np.array([A_BANDE + .1]))[0]
    def nappe_retour(u, v):                       # la meme surface que le retour avant de coin_interieur
        Q, P, Qf, Pf = _bord_porte(-.16, -.02, -15.3, A_BANDE + .10, u), f(u), _bord_porte(-.16, -.02, -15.3, A_BANDE + .10, np.array([1.0])), f(np.array([1.0])); w = np.clip((u - .55) / .45, 0, 1)[:, None] ** 2; m = Q + .5 * (P - Q); m = m + w * ((d[0], d[1], A_BANDE + .1) - (Qf + .5 * (Pf - Qf))); return np.where(v < .5, Q + 2 * v * (m - Q), m + (2 * v - 1) * (P - m))
    for v in (.16, .84):
        p, a, b = nappe_retour(k, v), nappe_retour(k + .01, v), nappe_retour(k, v + .01); n = np.cross(a - p, b - p); n /= np.linalg.norm(n, axis=1, keepdims=True); n *= np.sign(n[:, 2:]); R += list(zip(p, n))
    # chaque rivet est assis sur le maillage lui-meme : normale moyenne sous son carre, hauteur du point le plus haut, sinon une facette voisine le couperait
    import geo
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    o = geo.objet(coin_interieur(), "outil_coin"); co = np.empty(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3) / .0254; H = np.c_[co[:, 0], co[:, 2], -co[:, 1]]; t = BVHTree.FromPolygons(H.tolist(), [(g.vertices[i], g.vertices[j], g.vertices[k]) for g in o.data.polygons for i, j, k in (((0, 1, 2), (0, 2, 3), (1, 2, 3), (1, 3, 0)) if len(g.vertices) == 4 else [(0, m, m + 1) for m in range(1, len(g.vertices) - 1)])]); geo.jette(o); S_ = []          # les deux diagonales des faces a quatre cotes gauches
    for p, n in R:
        p, n = np.array(p, float), np.array(n, float); x = np.cross(n, (0, 1.0, .3)); x /= np.linalg.norm(x); y = np.cross(n, x); c = [t.ray_cast(Vector(p + .5 * n + i * x + j * y), Vector(-n), 1.0) for i, j in [(0, 0)] + [(.045 * i, .045 * j) for i in range(-4, 5) for j in range(-4, 5) if 0 < i * i + j * j < 19]]; c = [(np.array(q[0]), np.array(q[1]) * np.sign(np.array(q[1]) @ n)) for q in c if q[0] is not None]
        if not c: continue
        m = sum(v for _, v in c); m /= np.linalg.norm(m); q0 = c[0][0]; S_.append((q0 + m * max(0.0, max(float((q - q0) @ m) for q, _ in c)), m))
    return RB.pastille(S_, "rivets", 6.5, .010)


def vis_coin():
    A_, y = np.array(VIS_COIN).T; A_ = np.maximum(A_, -231.0); C = ["KARMAN_COIN_CARENAGE"]; p1 = T.seme(vis_cuvette(), assoit(reperes(A_, s_de_y(A_, y)), C, .2)); a = np.array([-199.68, -202.35, -207.75, -213.0, -222.15, -228.4]); t = t_bas(a); L = longueurs(t)[:, 5]; return p1 + T.seme(vis_cuvette(.225, .14), assoit(reperes(t, s_de_arc(t, L - np.array([1.30, 2.25, 1.95, 1.36, 1.20, .62]))), C, .18))      # resolu sur F-HAHF, porte ouverte (ref/vis_levre.py) [M]


def cloison_g():
    """fermeture de la partie fixe derriere la coupe : retour jusqu'a la peau, cloison au droit du mur, et bavette noire qui double le bord avant du mur par l'interieur. Les bords entrent dans la coque : aucun jour, et le dos clair du carenage ne se voit plus."""
    dans = EP - .02; y = np.array([-11.1, -11.9, -12.9, -13.8, -14.8, -15.7, -16.4, -16.95, -17.4, -17.75, -18.02, -18.22, -18.38, -18.54, -18.67]); a, s_ = ligne_coupe_vis(-CREUX - .10, y); a = np.maximum(a, -198.86); P = _interieur(a, s_, dans); Q = np.stack([np.minimum(S.flanc(y, a, 1, -.02)[:, 0], P[:, 0] - .02), P[:, 1], P[:, 2]], 1); p1 = feuille(np.stack([P, Q], 1), .05, "interieur_noir")
    ar = -198.86; t = np.full(10, ar); L0 = float(longueurs(np.array([ar]))[0, 5]); s0 = float(s_de_y(np.array([ar]), np.array([-18.50]))[0]); R1 = _interieur(t, np.linspace(s0, float(s_de_arc(np.array([ar]), np.array([L0 - .12]))[0]), 10), dans); K0, W1, W3, s3 = section_mur(np.array([ar])); tb = np.full(5, float(t_bas(ar))); Lb = float(longueurs(tb[:1])[0, 5]); R2 = _interieur(tb, s_de_arc(tb, np.linspace(Lb - .15, float(arcs(tb[:1], s3)[0][0]) - .3, 5)), dans); E = [(float(W1[0, 0]) - .16, float(W1[0, 1]) - .14), (float(S.flanc(np.array([-18.5]), np.array([ar]), 1, -.02)[0, 0]), -18.50)]
    C = [tuple(q[:2]) for q in np.r_[R1, R2]] + E; ab = np.array([-200.3, -199.5, -198.965, -198.80]); K0, W1, W3, s3 = section_mur(ab); r3 = np.minimum(.34, .25 * np.linalg.norm(W1 - W3, axis=1)); C3 = arcs(t_bas(ab), s3)[0]; B0 = nappe(t_bas(ab), s_de_arc(t_bas(ab), C3 - r3)); B3, B1 = _coin2(B0, W3, W1, r3[:, None], 4), _coin2(W3, W1, K0, .22, 3); G = np.concatenate([B3, B1, K0[:, None]], 1); dG = np.gradient(G[..., :2], axis=1); dG /= np.linalg.norm(dG, axis=2, keepdims=True); G = G + (EP - .012) * np.stack([-dG[..., 1], dG[..., 0], 0 * dG[..., 0]], 2)      # du bas vers la peau, le dedans est a gauche de la ligne
    G[:, -1, :2] += .05 * dG[:, -1]; return p1 + geo.extrusion(C, ar, ar + .05, fin="interieur_noir") + feuille(G[:, ::-1], .04, "interieur_noir")


def vis_joint_mur():
    """petites vis de la bande noire sur laquelle s'appuie le coin."""
    a = np.array([-201.2, -207.0, -213.0, -217.5, -220.6]); K0, W1, W3, _ = section_mur(a); P = .55 * K0 + .45 * W1; d = W1 - K0; d /= np.linalg.norm(d, axis=1, keepdims=True); N = np.cross((0, 0, 1.0), d); N = N * np.sign(N[:, :1]); return T.seme(vis_ras(.12), assoit([formes.repere(p, n, (0, 0, 1)) for p, n in zip(P, N)], ["KARMAN_CARENAGE_AR_G"], .1))


# ------------------------------------------------------------------ nervure de fermeture, cote aile
A_AV, A_AR = (43.25 - F.LONGERONS[k] / .0254 for k in ("avant", "arriere"))          # plans moyens des ferrures : -144,62 et -168,25
X_TOLE = 29.20                                    # ame de la nervure, en retrait de .4 dans le bord du carenage
# decoupes de l'ame (a, y) : passages des ferrures, trous d'allegement (a, y, rayon)
FENETRES = [(A_AV, -14.75, -23.25, 4.9), (A_AR, -18.15, -24.15, 4.9)]
ALLEGE = [(-131.2, -18.95, 1.35), (-137.35, -18.95, 2.15), (-152.1, -20.35, 2.35), (-160.35, -21.05, 2.2), (-176.0, -22.0, 1.75), (-181.6, -22.65, 1.3), (-186.2, -23.1, .8)]


def _anneau(C, prof, x0=X_TOLE, plat=True):
    """collerette d'un trou de l'ame : C contour (a, y) du trou fini, prof [(ecart vers l'exterieur du trou, enfoncement)]."""
    C = T.direct(np.asarray(C, float)); C = np.r_[C, C[:1]]; L = []
    for e, d in prof:
        Q = T.decale(C[:-1], e) if e else C[:-1]; Q = np.r_[Q, Q[:1]]; L.append(np.stack([np.full(len(Q), x0 - d), Q[:, 1], Q[:, 0]], 1))
    P = np.stack(L, 1); b = pan(None, None, P=P); k = b["N"].reshape(P.shape)
    if k[:, 0, 0].mean() < 0: b = pan(None, None, P=P[::-1]); k = b["N"].reshape(P.shape)
    k[0] = k[-1] = (k[0] + k[-1]) / np.linalg.norm(k[0] + k[-1], axis=1, keepdims=True)
    if plat: k[:, 0] = (1, 0, 0)
    b["N"] = k.reshape(-1, 3); return b


def _fenetre(ac, y1, y2, l, r=.85):
    return T.arrondi(np.array([(ac - l / 2, y2), (ac + l / 2, y2), (ac + l / 2, y1), (ac - l / 2, y1)]), r, .28)


def nervure(sg):
    """tole au profil d'emplanture, bord tombe vers le fuselage, passages des ferrures et trous d'allegement a bord roule."""
    T1 = _table()["T_BAS"]; th = np.r_[-196.9, -195.9, -194.4, -192, -189, -185, -181, -177, -173, -169, -165, -161, -157, -153, -149, -145, -141, -137.5, np.linspace(-134, T1 + 134, 13), T1 + np.array([138.0, 143, 149, 155, 161, 167, 173, 179, 184.5, 189, 192, 194.4, 195.9, 196.9])]; n = len(th); L = longueurs(th)[:, 5]; je = EP + .03
    def dedans(k): s_ = s_de_arc(th, L - k); return nappe(th, s_) - je * normale(th, s_)
    ka = np.linspace(0, 4.4, 111); X_ = np.stack([dedans(k)[:, 0] for k in ka], 1); k0 = np.array([ka[int(np.argmax(c < X_TOLE))] for c in X_]); g = (k0[:, None] + .85) * np.linspace(0, 1, 25); Q1 = dedans(g[:, -1]); G = np.stack([dedans(g[:, k]) for k in range(25)], 1);      # le plan de la tole coupe la face interieure a k0 du bord
    Q0 = np.stack([[np.interp(-X_TOLE, -c[:, 0], c[:, j]) for j in range(3)] for c in G]); tg = np.gradient(Q0, axis=0); w = np.cross(tg, (1.0, 0, 0)); w /= np.linalg.norm(w, axis=1, keepdims=True); c_ = np.array([X_TOLE, -19.5, -150.0]); m = Q0 + .3 * w; w = np.where(((m - Q0) * w).sum(1, keepdims=True) > 0, w, w)
    if ((c_ - Q0[n // 2]) @ w[n // 2]) < 0: w = -w
    for i in range(n):                            # corde du bord tombe : raccourcie tant qu'elle depasserait la face interieure du carenage dans un creux
        Ni = normale(np.full(25, th[i]), s_de_arc(np.full(25, th[i]), L[i] - g[i])); m0 = int(np.argmax(G[i, :, 0] < X_TOLE))
        for e in range(24, m0 + 2, -1):
            u = np.linspace(0, 1, e - m0 + 1)[:, None]; c = Q0[i] + u * (G[i, e] - Q0[i]); q = G[i, m0:e + 1]
            if (((c - q) * Ni[m0:e + 1]).sum(1) < .02).all(): break
        Q1[i] = G[i, e]
    h = np.full(n, .17); D = Q1 - Q0; D /= np.linalg.norm(D, axis=1, keepdims=True); B0, B1 = Q0 + h[:, None] * D, Q0 + h[:, None] * w; bord = pan(None, None, P=np.stack([Q1, B0, B1], 1)); bord["N"].reshape(n, 3, 3)[:, 2] = (1, 0, 0)
    trous = [T.direct(_fenetre(*f)) for f in FENETRES] + [T.direct(np.array(geo.cercle(a, y, r, 36 if r > 1.9 else 30 if r > 1 else 24))) for a, y, r in ALLEGE]; bords = [T.decale(t, .10 if i < 2 else .20) for i, t in enumerate(trous)]
    V, F_, _, _ = T.triangule(B1[:, 1:][:, ::-1], bords, (40.0, 40.0)); P = np.stack([np.full(len(V), X_TOLE), V[:, 1], V[:, 0]], 1); F_ = [tuple(int(k) for k in f) for f in F_]; f0 = F_[0]; x = np.cross(P[f0[1]] - P[f0[0]], P[f0[2]] - P[f0[0]])[0]; F_ = F_ if x > 0 else [f[::-1] for f in F_]
    ame = dict(P=P, N=np.tile((1.0, 0, 0), (len(P), 1)), F=F_, UV=V.copy(), fin=["primaire_vert"] * len(F_)); L_ = [bord, ame] + [_anneau(t, [(.10, 0), (0, .10), (0, .55)] if i < 2 else [(.20, 0), (0, .17)]) for i, t in enumerate(trous)]
    for b in L_: b["fin"] = ["primaire_vert"] * len(b["F"])
    return coque("KARMAN_CARENAGE_NERVURE_" + "GD"[sg < 0], L_, sg, ep=.05, fin_dos="primaire_vert", fin_chant="alu_brosse", tol=.02, vif=True)


def _sans_dessous(p, z):
    """retire les faces entierement sous la cote z : dessous plaque contre une autre piece."""
    g = [k for k, f in enumerate(p.f) if max(p.v[i][2] for i in f) > z]; p.f, p.uv, p.m = [p.f[k] for k in g], [p.uv[k] for k in g], [p.m[k] for k in g]; return p


def _rivet(r=.085, h=.045, n=8):
    """rivet a tete bombee, base en z = 0."""
    return geo.revolution([(0, r), (h, 0)], n, "alu_brosse", seuil=80)


def nervure_ferrage(sg):
    """raidisseurs, cadres des passages, rivets et raccords de tuyauterie portes par la nervure."""
    L = []; M = lambda a, y, x=X_TOLE: formes.repere((x, y, a), (1, 0, 0), (0, 1, 0))
    for a, y1, y2 in ((-140.75, -14.6, -23.6), (-148.55, -15.0, -24.1), (-156.25, -16.3, -24.35), (-164.35, -17.6, -24.5), (-172.15, -18.9, -24.4)):      # cornieres verticales
        C = [(0, 0), (.055, 0), (.055, .055), (.62, .055), (.62, 0), (.62, 0)]; q = geo.extrusion([(0, .012), (.60, .012), (.60, .065), (.055, .065), (.055, .37), (0, .37)], 0, y1 - y2, fin="primaire_vert"); R = np.eye(4); R[:3, 0], R[:3, 1], R[:3, 2], R[:3, 3] = (0, 0, -1), (1, 0, 0), (0, 1, 0), (X_TOLE, y2, a); d = np.linalg.det(R[:3, :3]); R[:3, 0] *= np.sign(d); L.append(q.T(R)); s_ = -np.sign(d)
        for y in np.linspace(y1 - .6, y2 + .6, 5): L.append(_rivet().T(M(a + s_ * .34, y, X_TOLE + .062)))
    for f in FENETRES:                            # cadres rapportes autour des passages
        C1 = T.decale(T.direct(_fenetre(*f)), .16); C2 = T.decale(T.direct(_fenetre(*f)), .62); q = _sans_dessous(geo.extrusion([(-a, y) for a, y in C2], .012, .075, [[(-a, y) for a, y in C1]], "alu_brosse"), .02); L.append(q.T(formes.repere((X_TOLE, 0, 0), (1, 0, 0), (0, 0, -1)))); C = T.decale(T.direct(_fenetre(*f)), .39); l = np.r_[0, np.cumsum(np.linalg.norm(np.roll(C, -1, 0) - C, axis=1))]; X = np.r_[C, C[:1]]
        for d in np.linspace(0, l[-1], 15)[:-1]: L.append(_rivet().T(M(np.interp(d, l, X[:, 0]), np.interp(d, l, X[:, 1]), X_TOLE + .072)))
    p = geo.somme(L); return p if sg > 0 else p.T(MIR)


# ------------------------------------------------------------------ ferrures de longeron
OEILS = [((27.30, -15.75), (24.60, -25.55)), ((27.30, -18.25), (24.80, -26.12))]      # axes des chapes haute et basse (x, y) : avant, arriere ; place mesuree sous les housses de la photo d'usine [R], x et rayon [E]
A_EQUERRE = -133.0                                # equerre triangulaire du nez : vue par la tranche sur la photo d'usine, de face sur une autre [R]
PIED = [(-13.95, -24.45), (-16.35, -25.20)]       # hauteurs couvertes par la semelle sur la peau


def _bande(y0, y1, a, d0, d1, n=14):
    """bande de peau vue dans le plan (x, y) du bras a, entre deux hauteurs et deux epaisseurs."""
    y = np.linspace(y0, y1, n); return np.concatenate([S.flanc(y, np.full(n, a), 1, d1)[:, :2], S.flanc(y, np.full(n, a), 1, d0)[::-1, :2]])


def _contour(g, q0, n, boite=(14.0, 30.0, -28.5, -12.0), pas=.13, poids=.9):
    """ligne g = 0 qui entoure le point q0 (sinon la plus longue), dans le sens direct, rendue en n points serres dans les courbes : carres marchants, puis deux pas de Newton."""
    x, y = np.arange(boite[0], boite[1], pas), np.arange(boite[2], boite[3], pas); X_, Y_ = np.meshgrid(x, y, indexing="ij"); Z = g(np.stack([X_.ravel(), Y_.ravel()], 1)).reshape(X_.shape); de = Z < 0; m = de[:-1, :-1].astype(int) + de[1:, :-1] + de[1:, 1:] + de[:-1, 1:]; suiv = {}; pt = {}
    for a, b in zip(*np.nonzero((m > 0) & (m < 4))):
        c = [(a, b), (a + 1, b), (a + 1, b + 1), (a, b + 1)]; e = [(0, a, b), (1, a + 1, b), (0, a, b + 1), (1, a, b)]; so, en = [], []
        for k in range(4):
            u, v = c[k], c[(k + 1) % 4]
            if de[u] != de[v]:
                r = Z[u] / (Z[u] - Z[v]); pt[e[k]] = (x[u[0]] + r * (x[v[0]] - x[u[0]]), y[u[1]] + r * (y[v[1]] - y[u[1]])); (so if de[u] else en).append((k, e[k]))
        for k, a_ in so: suiv[a_] = min(en, key=lambda t: (t[0] - k) % 4)[1]
    L, vus = [], set()
    for a_ in suiv:
        if a_ in vus: continue
        B, q = [], a_
        while q not in vus and q in suiv: vus.add(q); B.append(pt[q]); q = suiv[q]
        L.append(np.array(B))
    q0 = np.asarray(q0, float)[None]; D = [P for P in L if len(P) > 8 and T.aire(P) > 0 and T.dedans(q0, P)[0]] or [P for P in L if len(P) > 8]; P = max(D, key=len)
    for _ in range(3):
        k = len(P); h = 2e-3; v = g(np.concatenate([P, P + (h, 0), P - (h, 0), P + (0, h), P - (0, h)])).reshape(5, k); G = np.stack([v[1] - v[2], v[3] - v[4]], 1); G /= np.maximum(np.linalg.norm(G, axis=1, keepdims=True), 1e-9); P = P - np.clip(v[0], -.04, .04)[:, None] * G
    d = np.roll(P, -1, 0) - P; l = np.hypot(*d.T); t = np.arctan2(d[:, 1], d[:, 0]); v = np.abs((t - np.roll(t, 1) + PI) % (2 * PI) - PI); k = np.array([.25, .5, .25]); v = sum(k[z + 1] * np.roll(v, z) for z in (-1, 0, 1)); X = np.r_[0, np.cumsum(l + poids * v)]; x = np.linspace(0, X[-1], n, endpoint=False); Q = np.r_[P, P[:1]]; return [tuple(q) for q in np.stack([np.interp(x, X, Q[:, c]) for c in (0, 1)], 1)]


def _flasque(C, oeils, poches, z0, z1, c=.06, creux=.15, fin="cadmium_jaune"):
    """flasque plein de z0 a z1 : contour C, oeils [(x, y, rayon d'alesage, rayon de la bague)], poches usinees [contour], chanfrein c sur la face z1."""
    p = geo.Piece(); n = len(C); Q = formes.rentre(C, c); u = np.r_[0, np.cumsum([math.dist(C[k], C[(k + 1) % n]) for k in range(n)])]
    def bande(A_, B_, za, zb, sens, fi, dec, h):
        m = len(A_); V = [(x, y, za) for x, y in A_] + [(x, y, zb) for x, y in B_]; l = np.r_[0, np.cumsum([math.dist(A_[k], A_[(k + 1) % m]) for k in range(m)])]; F_ = [(k, (k + 1) % m, m + (k + 1) % m, m + k)[::sens] for k in range(m)]; U = [[(dec + l[k], 0), (dec + l[k + 1], 0), (dec + l[k + 1], h), (dec + l[k], h)][::sens] for k in range(m)]; p.ajoute(V, F_, U, fi)
    def face(B, z, haut, fi, dec):
        X = [q for b in B for q in b]; F_, U = [], []
        for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in b] for b in B]):
            a, b_, e = (X[k] for k in t); s_ = (b_[0] - a[0]) * (e[1] - a[1]) - (b_[1] - a[1]) * (e[0] - a[0])
            if abs(s_) > 1e-10: t = t if (s_ > 0) == haut else t[::-1]; F_.append(tuple(t)); U.append([(dec + (X[k][0] if haut else -X[k][0]), X[k][1]) for k in t])
        p.ajoute([(x, y, z) for x, y in X], F_, U, fi)
    ale = [geo.cercle(x, y, r, 16) for x, y, r, _ in oeils]; bag = [geo.cercle(x, y, r, 24) for x, y, _, r in oeils]
    bande(C, C, z0, z1 - c, 1, fin, 3000, z1 - z0); bande(C, Q, z1 - c, z1, 1, fin, 3000 + 60, c * 1.4); face([C] + ale, z0, False, fin, 100); face([Q] + bag + list(poches), z1, True, fin, 0)
    for k, (a, b) in enumerate(zip(ale, bag)): face([b, a], z1, True, "bronze", 200 + 5 * k); bande(a, a, z0, z1, -1, "bronze", 3200 + 10 * k, z1 - z0)
    for k, q in enumerate(poches): b = formes.rentre(q, .05); bande(q, b, z1, z1 - creux, 1, fin, 3400 + 30 * k, creux); face([b], z1 - creux, True, fin, 0)
    return _fond(p)


def _fond(p, tol=1e-6):
    """soude les sommets confondus d'une piece faite de morceaux jointifs."""
    k = np.round(p.v / tol / 20).astype(np.int64); _, i, r = np.unique(k, axis=0, return_index=True, return_inverse=True); r = np.asarray(r).ravel(); q = geo.Piece(); q.v = p.v[i]; q.f = [tuple(int(r[a]) for a in f) for f in p.f]; q.uv = p.uv; q.m = p.m; return q


def ferrure(i, sg):
    """ferrure usinee : semelle cintree boulonnee sur la peau, deux flasques a chape haute et basse, ame mediane, oeils bagues."""
    if sg < 0: return ferrure(i, 1).T(MIR)
    import fonte as fo
    ac = (A_AV, A_AR)[i]; (hx, hy), (bx, by) = OEILS[i]; y0, y1 = PIED[i]; pol = fo._polygone; e1, e2 = np.array([hx, hy]), np.array([bx, by]); coq = lambda c, r, u, v: pol(formes.enveloppe([(*c, r)] + [(*q, .10) for q in S.flanc(np.linspace(u, v, 5), np.full(5, ac), 1, .30)[:, :2]]))
    Y = np.linspace(-11, -26.8, 26); dehors_ = pol(np.concatenate([S.flanc(Y, np.full(26, ac), 1, .27)[:, :2], [(0, -26.8), (0, -11)]])); gh, gb, gc = coq(e1, 1.05, y0 - .35, y0 - 4.0), coq(e2, .95, y1 + .85, y1 + 5.3), pol(_bande(y0 - .35, y1 + .85, ac, .1, 1.15)); d1, d2 = (lambda q: np.linalg.norm(q - e1, axis=1)), (lambda q: np.linalg.norm(q - e2, axis=1))
    corps = lambda q: np.maximum(fo._u2(fo._u2(gh(q), gb(q), 1.2), gc(q), 1.2), -dehors_(q)); poche = lambda q: np.maximum.reduce([corps(q) + .30, 1.12 - d1(q), 1.05 - d2(q), .55 - dehors_(q)]); ame = lambda q: np.maximum.reduce([corps(q) + .14, 1.70 - d1(q), 1.6 - d2(q)])
    ym = .5 * (y0 + y1); pm = S.flanc(np.array([ym, y0 - 2.0, y1 + 2.2]), np.full(3, ac), 1, .9)[:, :2]; C = _contour(corps, pm[0], 42); g1, g2 = e1 + .52 * (pm[1] - e1), e2 + .5 * (pm[2] - e2); po = [_contour(poche, g, 14) for g in (g1, g2) if poche(np.array([g]))[0] < -.05]
    if len(po) == 2 and math.dist(np.mean(po[0], 0), np.mean(po[1], 0)) < .3: po = [_contour(poche, g2, 24)]
    f = _flasque(C, [(hx, hy, .46, .70), (bx, by, .42, .64)], po, .56, 1.04); L = [f.T(geo.tra(0, 0, ac)), f.T(geo.tra(0, 0, ac) @ np.diag([1.0, 1, -1, 1]))]; L.append(geo.extrusion(_contour(ame, pm[0], 20), ac - .16, ac + .16, fin="cadmium_jaune"))
    n = 9; y = np.linspace(y0, y1, n); pr = [(-2.3, .012), (2.3, .012), (2.3, .27), (2.22, .34), (-2.22, .34), (-2.3, .27)]; V = np.stack([S.flanc(y, np.full(n, ac + e), 1, d) for e, d in pr], 1); m = len(pr); F_, U = [], []; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[:, 1], axis=0), axis=1))]; h = np.r_[0, np.cumsum([math.dist(pr[k], pr[(k + 1) % m]) for k in range(m)])]
    for a in range(n - 1):
        for k in range(m): b = (k + 1) % m; F_.append((a * m + k, (a + 1) * m + k, (a + 1) * m + b, a * m + b)); U.append([(l[a], h[k]), (l[a + 1], h[k]), (l[a + 1], h[k + 1]), (l[a], h[k + 1])])
    F_ += [tuple(range(m))[::1], tuple(range((n - 1) * m, n * m))[::-1]]; U += [[(40 + e, d) for e, d in pr], [(50 - e, d) for e, d in pr[::-1]]]; q = geo.Piece().ajoute(V.reshape(-1, 3), F_, U, "cadmium_jaune"); vol = sum(float(np.dot(q.v[f[0]], np.cross(q.v[f[k]] - q.v[f[0]], q.v[f[k + 1]] - q.v[f[0]]))) for f in q.f for k in range(1, len(f) - 1))
    if vol < 0: q.f = [t[::-1] for t in q.f]; q.uv = [t[::-1] for t in q.uv]
    return geo.somme(L + [q])


def ferrures_boulons(sg):
    """boulons des semelles des ferrures."""
    L = []; b = formes.propre(_sans_dessous(geo.six_pans(.44, .20, fin="visserie"), 1e-6))      # sans le dessous, plaque sur la semelle
    for i, ac in enumerate((A_AV, A_AR)):
        y0, y1 = PIED[i]; y = np.linspace(y0 - .55, y1 + .55, 4)
        for s_ in (1, -1):
            a = np.full(4, ac + s_ * 1.78); P, Q = S.flanc(y, a, 1, .335), S.flanc(y, a, 1, .435); L += [b.T(formes.repere(p, q - p, (0, 0, 1)) @ geo.rot("Z", 17.0 * k)) for k, (p, q) in enumerate(zip(P, Q))]
    p = geo.somme(L); return p if sg > 0 else p.T(MIR)


# ------------------------------------------------------------------ peau nue sous le carenage
A_PATTES = {1: [a for a in VIS_HAUT_G if a < -140 and abs(a - A_JOINT1) > 1], -1: [a for a in VIS_HAUT_D if a < -140 and abs(a - A_JOINT1) > 1 and a not in (-191.45, -227.3)]}      # une patte a ecrou prisonnier par vis de la bande [M]
RAIL_NEZ = [(-124.6, -18.95), (-125.35, -17.8), (-126.2, -16.6), (-127.4, -15.5), (-129.0, -14.4), (-131.2, -13.35), (-133.6, -12.72), (-136.4, -12.35)]      # rail courbe du nez [R]
TROUS_R = [(-150.96, -19.55), (-155.41, -19.6), (-160.25, -19.8), (-153.40, -21.4), (-151.24, -22.85), (-155.69, -22.95)]; PETITS = [(-159.5, -22.45), (-160.7, -22.45), (-161.65, -22.45), (-163.0, -22.5), (-129.4, -17.5), (-131.2, -17.6)]      # trous sous l'aile [R]


def _ligne(A_, Y_):
    """ligne (a, y) du flanc gauche -> carte et contour (u, a) pour T.moulure."""
    k = T.Carte(110.0); return k, k.flanc(np.stack([np.asarray(A_, float), np.asarray(Y_, float)], 1), 1)


def _sur_peau(a, y, d=0.0):
    """reperes poses sur la peau nue, Z sortant, X vers l'avant."""
    a, y = np.atleast_1d(np.asarray(a, float)), np.atleast_1d(np.asarray(y, float)); P, Q = S.flanc(y, a, 1, d), S.flanc(y, a, 1, d + .1); return [formes.repere(p, q - p, (0, 0, 1)) for p, q in zip(P, Q)]


def _barre(k, C, pr, fin):
    return T.moulure(k, C, pr, fin, ferme=False, bord=(12, 12))


def couvre_joints():
    """mastic noir au fond des trois joints transversaux (nez, bande superieure, zigzag) : on ne voit pas le jour a travers. Deux faces sans chant."""
    L = []; e = .12; G = np.r_[.13, np.array(G_ZIG)[3:-1], .995]
    def zig(q): g, z = zigzag(q); return bas_de_g(np.interp(G, g, z), G)
    def nez(q):
        K = _table(); tn = np.linspace(K["T_BAS"] + 127, K["T_BAS"] + 135, 80); R = []
        for g in np.r_[.13, np.linspace(.2, .9, 7), .995]: s_ = s_de_arc(tn, longueurs(tn)[:, 5] * g); a = nappe(tn, s_)[:, 2]; t0 = float(np.interp(-(A_JOINT_NEZ - q), -a, tn)); R.append((t0, float(np.interp(t0, tn, s_))))
        return np.array(R).T
    def haut(q): t = np.array([A_JOINT1 - q]); s_ = np.r_[.06, 1.0, 1.85, noeuds(t, 7, 2.2, 4.98)[0]]; return np.full(11, t[0]), s_
    for f in (zig, nez, haut):
        (t1, s1), (t2, s2) = f(-e), f(e); N1, N2 = normale(t1, s1), normale(t2, s2); d = np.where(s1 < 2.1, .045, .078)[:, None] if f is haut else .078; P = np.stack([nappe(t1, s1) - d * N1, nappe(t2, s2) - d * N2], 1); n = len(P); F_ = _facettes(n, 2); x = np.cross(P[1:, 0] - P[:-1, 0], P[:-1, 1] - P[:-1, 0]); F_ = F_ if (x * N1[:-1]).sum() > 0 else [q[::-1] for q in F_]
        u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, 0], axis=0), axis=1))]; U = np.stack([np.repeat(u, 2), np.tile([0, 2 * e], n)], 1); L.append(geo.Piece().ajoute(P.reshape(-1, 3), F_, [[tuple(U[k]) for k in q] for q in F_], "joint_noir")); F_ = [q[::-1] for q in F_]; L.append(geo.Piece().ajoute((P - .014 * N1[:, None]).reshape(-1, 3), F_, [[tuple(U[k]) for k in q] for q in F_], "joint_noir"))
    return L


def rails(sg):
    """rails de fixation du carenage : rail courbe du nez, rail droit a pattes, couvre-joints."""
    L = couvre_joints(); pr = [(-.34, .012), (.34, .012), (.10, .060), (.06, .14), (-.06, .14), (-.10, .060)]; fi = "alu_brosse"
    a = np.r_[-139.4, -147, -158, -170, -182, -194.4] if sg > 0 else np.r_[-139.4, -147, -158, -170, -182, -194, -204, -213.5, -222.5]; k, C = _ligne(a, _rang_haut(a) - .46); L.append(_barre(k, C, pr, fi)); k, C = _ligne(*np.array(RAIL_NEZ).T); L.append(_barre(k, C, pr, fi))
    for y0, y1, w, e in ((-12.95, -19.7, .82, .085), (-19.55, -26.1, .5, .075)): y = np.linspace(y0, y1, 6); k, C = _ligne(np.full(6, A_JOINT1), y) if y1 > -21 else (T.Carte(150.0), T.Carte(150.0).de_points(S.point(np.linspace(S.theta_y(np.array([y0]), np.array([A_JOINT1]), 1)[0], S.theta_y(np.array([y1]), np.array([A_JOINT1]), 1)[0], 6), np.full(6, A_JOINT1), 0))); L.append(_barre(k, C, [(-w, .012), (w, .012), (w, e), (-w, e)], fi))
    p = geo.extrusion([(.36, .37), (-.36, .37), (-.36, .0), (-.19, -.21), (.19, -.21), (.36, .0)], .058, .105, fin=fi); p = _sans_dessous(p, .06) + geo.revolution([(.10, .18), (.15, .15), (.15, 0)], 6, "visserie", seuil=30); a = np.array(A_PATTES[sg]); L += [p.T(M) for M in _sur_peau(a, _rang_haut(a))]
    p = geo.somme(L); return p if sg > 0 else p.T(MIR)


def peau_nue(sg):
    """lisse horizontale entre les ferrures, passages sombres de la paroi, trous sous l'aile, equerre triangulaire du nez."""
    L = []; a = np.array([-147.35, -153.5, -159.5, -165.55]); y = np.array([-16.95, -17.15, -17.32, -17.5]); k, C = _ligne(a, y); L.append(_barre(k, C, [(0, .012), (.85, .012), (.85, .075), (.07, .075), (.07, 1.20), (0, 1.20)], "primaire_vert")); d = k.flanc(np.array([(-155.0, -17.2)]), 1); V = L[-1].v; bas = V[:, 1].min(); s_ = -1 if bas < -17.95 else 1; L += [_rivet().T(M) for M in _sur_peau(np.linspace(-148.3, -164.7, 9), np.interp(np.linspace(-148.3, -164.7, 9), a[::-1], y[::-1]) + s_ * .45, .072)]
    b = geo.revolution([(.020, 0), (.066, .41), (.012, .52)][::-1], 10, fins=["caoutchouc_noir", "interieur_noir"], seuil=20); b = b if b.v[:, 2].max() > 0 else b; L += [b.T(M) for M in _sur_peau(*np.array(TROUS_R).T)]; q = geo.revolution([(.014, .17), (.014, 0)], 7, "interieur_noir"); L += [q.T(M) for M in _sur_peau(*np.array(PETITS).T)]
    for ac, yc, l, h in ((-135.9, -20.5, 2.9, 3.9), (-172.6, -20.9, 2.3, 2.1)):      # passages sombres devant et derriere les longerons
        k = T.Carte(120.0); R = T.arrondi(np.array([(-l / 2, -h / 2), (l / 2, -h / 2), (l / 2, h / 2), (-l / 2, h / 2)]) + (ac, yc), .75, .6); C = T.direct(k.flanc(R, 1)); L.append(T.moulure(k, C, [(-.05, .012), (.25, .012), (.0, .090)], "alu_brosse", bord=(2.4, 2.4))); C = T.serre(T.propre(C), 2.4, 2.4); P = k.point(C, .016); c = P.mean(0) + .05 * np.array([1.0, -.6, 0]); n = len(P); L.append(geo.Piece().ajoute(np.r_[P, k.point(C.mean(0)[None], .016)], [(i, (i + 1) % n, n) for i in range(n)], [[(C[i][1], C[i][0]), (C[(i + 1) % n][1], C[(i + 1) % n][0]), (C.mean(0)[1], C.mean(0)[0])] for i in range(n)], "interieur_noir"))
    # equerre triangulaire a trois trous dressee devant la ferrure avant, et sa semelle rivee [R]
    a = A_EQUERRE; sk = lambda y, d: S.flanc(np.atleast_1d(np.asarray(y, float)), np.full(np.size(y), a), 1, d)[:, :2]; y = np.linspace(-15.9, -23.35, 9); C = np.concatenate([sk(y, .05), T.arrondi(np.array([sk(-23.35, .05)[0], (27.55, -23.25), sk(-15.9, .05)[0]]), [0, .45, 0], .25)[1:-1]]); tr = [geo.cercle(x, yy, r, n) for x, yy, r, n in ((24.35, -19.15, 1.05, 16), (21.55, -22.25, .58, 12), (25.75, -22.35, .52, 12))]; L.append(geo.extrusion([tuple(q) for q in C], a - .035, a + .035, tr, "primaire_vert"))
    n = 7; y = np.linspace(-16.1, -23.2, n); L.append(feuille(np.stack([S.flanc(y, np.full(n, a + e), 1, .085) for e in (.0, .85)], 1)[::-1], .065, "primaire_vert")); y = np.linspace(-16.5, -22.8, 9); P, Q = S.flanc(y, np.full(9, a + .5), 1, .082), S.flanc(y, np.full(9, a + .5), 1, .2); L += [_rivet(.12, .07).T(formes.repere(p, q - p)) for p, q in zip(P, Q)]
    p = geo.somme(L); return p if sg > 0 else p.T(MIR)


def _epure(P, tol=.03):
    """points utiles d'une trajectoire : ecart a la ligne brisee sous tol."""
    P = np.asarray(P, float); g = {0, len(P) - 1}; pile = [(0, len(P) - 1)]
    while pile:
        a, b = pile.pop()
        if b - a < 2: continue
        d = P[b] - P[a]; X = P[a + 1:b] - P[a]; e = np.linalg.norm(X - (X @ d / max(d @ d, 1e-12))[:, None] * d, axis=1); k = a + 1 + int(e.argmax())
        if e.max() > tol: g.add(k); pile += [(a, k), (k, b)]
    return P[sorted(g)]


def tuyaux(sg):
    """conduites et faisceau de l'aile, debranches et bouches ; tresses de masse ; tube vertical derriere la ferrure avant."""
    L = []; sort = lambda a, y, d: S.flanc(np.array([y]), np.array([a]), 1, d)[0]
    for (a, y), fin_, r, fi, bou in ((TROUS_R[0], (28.45, -20.0, -151.3), .25, "alu_brosse", "nylon_bleu"), (TROUS_R[3], (28.35, -21.2, -152.9), .19, "alu_brosse", "rouge_vif"), (TROUS_R[5], (28.4, -21.9, -159.5), .22, "flexible_noir", "rouge_vif"), (TROUS_R[2], (28.35, -20.3, -160.9), .28, "gaine_noire", None)):
        f = np.array(fin_); P = formes.souple([sort(a, y, .02), sort(a, y, 1.0), .45 * sort(a, y, 1.6) + .55 * (f - (2.2, 0, 0)), f - (1.0, 0, 0), f], .5); P = _epure(P, .07); L.append(formes.balaye(P, r, 9 if r > .24 else 8, fi, bouts=False)); M = formes.repere(P[-1] - (.12, 0, 0), (1, 0, 0))
        L.append((geo.revolution([(0, r), (0, r * 1.7), (.34, r * 1.7), (.40, r * 1.5), (.40, 0)], 6, bou, seuil=20) if bou else geo.revolution([(0, r), (0, .40), (.12, .42), (.12, .50), (.46, .50), (.50, .46), (.50, .34), (.42, .32), (.42, 0)], 11, fins=["anodise_noir"] * 6 + ["interieur_noir"] * 2, seuil=30)).T(M))
    y = np.linspace(-15.2, -24.2, 7); L.append(formes.balaye(S.flanc(y, np.full(7, A_AV - 2.75), 1, .30), .15, 8, "alu_brosse"))
    Q = [sort(-125.9, -19.6, .02), sort(-127.6, -19.5, 1.0), np.array([24.15, -19.3, A_EQUERRE]), sort(-137.6, -19.0, 1.35), sort(-141.2, -18.3, .9), sort(-142.6, -18.2, .02)]; L.append(formes.balaye(_epure(formes.souple(Q, .6), .08), .30, 9, "gaine_noire", bouts=False)); L.append(formes.balaye(_epure(formes.souple([q + (.42, .20, 0) if 0 < n_ < 5 else q + (0, .5, 0) for n_, q in enumerate(Q)], .6), .08), .13, 8, "cable_blanc", bouts=False)); c = Q[3]; L.append(geo.revolution([(-.8, .30), (-.8, .46), (-.1, .46), (-.1, .54), (.5, .54), (.5, .44), (.9, .44), (.9, .30)], 10, fins=["nylon_bleu"] * 4 + ["cable_blanc"] * 3, seuil=30).T(formes.repere(c, Q[4] - Q[2])))      # faisceau dans le grand trou de l'equerre, et sa fiche bleue
    for ac, y0, s_ in ((A_AV, -20.3, -1), (A_AR, -21.0, -1)):      # tresses entre ferrure et peau
        a0 = ac + s_ * 1.3; Q = [S.flanc(np.array([y0]), np.array([a0]), 1, .40)[0], S.flanc(np.array([y0 - .3]), np.array([a0 + s_ * .9]), 1, .95)[0], S.flanc(np.array([y0 - .9]), np.array([a0 + s_ * 2.0]), 1, .75)[0], S.flanc(np.array([y0 - 1.3]), np.array([a0 + s_ * 2.7]), 1, .08)[0]]; P = formes.souple(Q, .75); L.append(formes.balaye(P, 1.0, 4, "tresse_metal", aplat=(.045, .20, (0, 1, 0))))
    p = geo.somme(L); return geo.lisse(p if sg > 0 else p.T(MIR), 47)      # tubes a 8 et 9 cotes, ombres lisses


# ------------------------------------------------------------------ porte a oxygene et tete de bouteille (cotes a gauche, posees en miroir a droite)
AXE_OXY = np.array([MV.A, MV.B]) * (-1, 1, 1)                                       # axe de la charniere (ici cote gauche), le long du bord haut, .035 au-dessus de la face exterieure
SERRURE_OXY = (-203.70, -19.62); PLAQUE29 = (-203.60, -18.60)                       # centres de la serrure et de la plaque (a, y) [M]
MANO = (-202.55, -17.55, 1.60)                                                       # manometre : (a, y, profondeur) de son embase [E]
BOUT = lambda a: np.array([25.5, -20.8, -181.2]) + (a + 181.2) / -18.0 * np.array([-.4, 1.0, -18.0])      # axe de la bouteille, incline comme le dessous du carenage [E]


def _oxy(a, y, d=0.0, x=(0, 0, 1)):
    """repere sur la face exterieure de la queue : Z sortant, X vers x, a la profondeur d (positive vers l'interieur)."""
    s_ = s_de_y(np.array([a]), np.array([y])); P, N = nappe(np.array([a]), s_)[0], normale(np.array([a]), s_)[0]; return formes.repere(P - d * N, N, x)


def porte_oxy(): return coque("KARMAN_PORTE_OXY_PANNEAU", [pan_plan(contour_oxy(-CREUX), [], 1.6)], -1, fin_dos="fuselage_ext", tol=.006, enf=0)


def _charniere(mobile):
    A, B = AXE_OXY; u = (B - A) / np.linalg.norm(B - A); l = float(np.linalg.norm(B - A)); m = 7; L = []; c = l / m
    for k in range(m):
        if (k % 2 == 1) == mobile: L.append(geo.revolution([(k * c + .03, 0), (k * c + .03, .062), ((k + 1) * c - .03, .062), ((k + 1) * c - .03, 0)], 9, "fuselage_ext", seuil=60).T(formes.repere(A, u, (1, 0, 0))))
    return L


def porte_oxy_ferrures():
    """serrure ronde a poussoir, bandeau de charniere et ses rivets, languette interieure."""
    L = _charniere(True); a, y = SERRURE_OXY; M = _oxy(a, y); L.append(geo.revolution([(-.05, .425), (.022, .425), (.034, .40), (.034, .315), (-.02, .295), (-.02, .265), (.022, .25), (.022, 0)][::-1][::-1], 20, "inox", seuil=30).T(M)); L.append(geo.revolution([(-.62, 0), (-.62, .20), (-.40, .20), (-.40, .30), (-.07, .30)], 16, "acier_nu", seuil=30).T(M))
    L.append(geo.boite((-.17, .17), (-.12, 1.02), (-.56, -.47), "acier_nu", .06).T(_oxy(a, y, 0, (0, 0, 1))))      # languette, vers le bas
    A_ = np.linspace(-201.3, -206.1, 5); v = [(q, float(np.interp(q, [-206.7, -200.7], [-16.05, -15.85]))) for q in A_]; G = np.array([[(_oxy(q, yy - e, EP + .015))[:3, 3] for e in (.12, .64)] for q, yy in v]); L.append(feuille(G, .03, "alu_brosse", "alu_brosse"))
    for q in np.linspace(-201.6, -205.8, 5): L.append(_rivet(.07, .035, 7).T(_oxy(q, float(np.interp(q, [-206.7, -200.7], [-16.05, -15.85])) - .51, EP + .012) @ np.diag([1.0, -1, -1, 1])))
    return geo.lisse(geo.somme(L).T(MIR), 41)


def feuillure_oxy():
    """cadre d'appui de la porte, colle derriere le bord du trou, et noeuds fixes de la charniere."""
    C0, C1 = contour_oxy(.40), contour_oxy(-.30); C0, C1 = np.r_[C0, C0[:1]], np.r_[C1, C1[:1]]; k = np.unique(np.r_[np.arange(0, len(C0) - 1, 1), len(C0) - 1]); R = []
    for C in (C0[k], C1[k]): t, s_ = du_plan(C); R.append(nappe(t, s_) - (EP + .028) * normale(t, s_))
    b = pan(None, None, P=np.stack(R, 1), fin="joint_noir"); N = b["N"]
    if N[:, 0].mean() < 0: b = pan(None, None, P=np.stack(R, 1)[::-1], fin="joint_noir")
    A_ = np.linspace(-196.6, -210.6, 8); y0, y1 = Y_HAUT(A_) - 1.3, np.interp(A_, [-212, -204.5, -196], [-22.6, -23.7, -24.6]); G = np.stack([S.flanc(y0 + f * (y1 - y0), A_, 1, .05) for f in np.linspace(0, 1, 7)], 1); d = pan(None, None, P=G, fin="primaire_vert"); d = d if d["N"][:, 0].mean() > 0 else pan(None, None, P=G[::-1], fin="primaire_vert")      # tole au primaire vert collee sur le fuselage, au fond de la baie [E]
    return geo.lisse(geo.somme([coque(None, [b], 1, ep=.05, fin_dos="composite_blanc", fin_chant="composite_blanc", vif=True), coque(None, [d], 1, ep=.035, fin_dos="primaire_vert", fin_chant="primaire_vert", vif=True)] + _charniere(False)).T(MIR), 41)


def bouteille_oxy():
    """bouteille verte couchee dans la queue droite du carenage, ses deux colliers et leurs pattes."""
    r = 2.35; e = .07; pr = [(0, 0), (0, 1.1), (.55, 1.95), (1.35, r)]; fi = ["vert_vif"] * 3
    for z in (3.6, 12.4): pr += [(z, r), (z, r + e), (z + .9, r + e), (z + .9, r)]; fi += ["vert_vif", "caoutchouc_noir", "caoutchouc_noir", "caoutchouc_noir"]
    pr += [(15.7, r), (16.6, 1.95), (17.25, 1.15), (17.45, .60), (18.0, .60), (18.0, 0)]; fi += ["vert_vif"] * 4 + ["bronze"] * 2; L = [geo.revolution(pr, 24, fins=fi, seuil=40).T(formes.repere(BOUT(-181.2), BOUT(-199.2) - BOUT(-181.2), (0, 1, 0)))]
    for a in (-185.25, -194.05):                   # pattes triangulaires grises
        X, Y = BOUT(a)[:2]; q = S.flanc(Y + np.array([2.9, 1.0, -.9]), np.full(3, a), 1, .012)[:, :2]; L.append(geo.extrusion([tuple(q[0]), tuple(q[1]), tuple(q[2]), (X - 1.30, Y - 2.06), (X - 2.42, Y - .4), (X - 1.30, Y + 2.06)], a - .06, a + .06, fin="plaque_grise"))
    return geo.somme(L).T(MIR)


def tete_oxy():
    """tete de bouteille : bloc, robinet d'isolement, manometre, prise de remplissage a bouchon, contacteur et conduites."""
    L = []; B = _oxy(-203.75, -19.6, 2.75); L.append(formes.bloc(formes.rect(3.5, 1.25, .22, pas=45), 0, .95, .07, "bronze").T(B)); L.append(geo.revolution([(0, .42), (0, .52), (2.4, .52), (2.4, 0)], 12, "bronze", seuil=30).T(formes.repere(BOUT(-199.1), BOUT(-199.2) - BOUT(-181.2), (0, 1, 0))))
    G = _oxy(*MANO); L.append(geo.revolution([(0, 0), (0, .86), (.62, .90), (.68, .98), (.80, .98), (.84, .90), (.76, .80), (.70, .80), (.70, 0)], 24, fins=["anodise_noir"] * 6 + ["autocollant_blanc"] * 2, seuil=30).T(G)); L.append(formes.balaye(formes.souple([_oxy(-202.75, -19.25, 2.1)[:3, 3], _oxy(-202.65, -18.5, 1.95)[:3, 3], G[:3, 3]], .7), .16, 9, "bronze", bouts=False))
    C = _oxy(-205.15, -17.7, 1.75); L.append(geo.revolution([(0, 0), (0, .30), (.22, .30), (.22, .21), (.42, .21), (.42, .33), (.95, .33), (1.02, .27), (1.02, 0)], 16, fins=["bronze"] * 4 + ["anodise_noir"] * 4, seuil=30).T(C)); L.append(formes.balaye(formes.souple([_oxy(-204.95, -19.25, 2.1)[:3, 3], _oxy(-205.1, -18.45, 2.0)[:3, 3], C[:3, 3]], .7), .16, 9, "bronze", bouts=False))
    V = _oxy(-204.25, -19.6, 1.85); L.append(geo.revolution([(0, .20), (.42, .20)], 8, "acier_nu").T(V)); lob = [tuple((.72 if k % 4 < 2 else .56) * np.array([math.cos(q), math.sin(q)])) for k, q in enumerate(np.linspace(0, 2 * PI, 24, endpoint=False))]; L.append(formes.bloc(lob, .38, .68, .05, "vert_vif").T(V))
    L.append(geo.boite((-.28, .28), (-.2, .2), (0, .42), "anodise_noir").T(_oxy(-202.9, -19.65, 1.85))); at = lambda a, y, d: _oxy(a, y, d)[:3, 3]; L.append(formes.balaye(formes.souple([at(-202.9, -19.65, 1.6), at(-202.2, -20.2, 1.4), at(-201.2, -20.1, 2.1), at(-200.0, -19.2, 3.4)], 1.0), .06, 5, "gaine_noire"))
    f = S.flanc(np.array([-18.6]), np.array([-208.6]), 1, .02)[0]; L.append(formes.balaye(formes.souple([at(-205.4, -19.55, 2.4), at(-206.6, -19.45, 2.4), at(-207.6, -18.9, 2.9), f], .9), .15, 9, "inox")); L.append(formes.balaye(formes.souple([at(-203.6, -20.05, 2.5), at(-203.7, -20.9, 2.6), at(-203.9, -21.8, 2.4)], .8), .13, 9, "inox"))
    return geo.lisse(geo.somme(L).T(MIR), 41)


# ------------------------------------------------------------------ purges de carburant sous l'emplanture
def purge(sg):
    """purge de reservoir a l'emplanture : pastille rouge, soupape, et trou noir voisin (dessous du carenage)."""
    L = []; t, s_ = bas_de_g(np.array([-153.9, -150.6]), np.array([.905, .93])); M = reperes(t, s_, 1, angle=0.0); C = ["KARMAN_CARENAGE_DESSOUS_G"]; M = assoit(M[:1], C, 1.0) + assoit(M[1:], C, .5); L.append(geo.revolution([(-.06, 1.32), (.022, 1.30), (.022, 0)], 28, "rouge_peint", seuil=30).T(M[0])); L.append(geo.revolution([(.0, .42), (.058, .40), (.058, .27), (.030, .24), (.030, 0)], 14, fins=["visserie"] * 3 + ["fond_vis"], seuil=30).T(M[0])); L.append(geo.revolution([(-.04, .62), (.03, .60), (.03, .50), (.006, .48), (.006, 0)], 16, fins=["fuselage_ext"] * 2 + ["interieur_noir"] * 2, seuil=30).T(M[1])); p = geo.somme(L); return p if sg > 0 else p.T(MIR)


def etiquettes():
    """plaques 28 (dedans) et 29 (dehors) de la porte a oxygene, cadran du manometre : cotes gauches, posees en miroir a droite."""
    M29 = _oxy(*PLAQUE29); M28 = _oxy(-203.70, -17.86, EP); G = _oxy(*MANO) @ geo.tra(0, 0, .70); D = []
    for nom, sur, M, sens, k, lib, ref in (("karman_oxy_service", "KARMAN_PORTE_OXY_PANNEAU", M29, 1, dict(forme="rect"), "Plaquette n° 29 de la porte à oxygène : point de service, aucun lubrifiant", "[O] [M]"),
                                           ("karman_oxy_abaque", "KARMAN_PORTE_OXY_PANNEAU", M28, -1, dict(forme="rect"), "Plaquette n° 28, face intérieure de la porte à oxygène : pression de charge selon la température", "[O]"),
                                           ("karman_oxy_cadran", "KARMAN_OXY_TETE", G, 1, dict(forme="disque", plat="haut"), "Cadran du manomètre d'oxygène, 0 à 2000 psi", "[O] [E]")):
        m = MIR @ M; l, h = TAILLES[nom]; D.append(dict(nom=nom, sur=sur, o=tuple(m[:3, 3]), n=tuple(sens * m[:3, 2]), x=(0, 0, 1), l=l, h=h, libelle=lib, ref=ref, **k))
    return D


def pieces():
    DECORS[:] = etiquettes(); L = []
    NIV = dict(niv=5, part1=.6, part2=.3, part3=.15, garde=1, ouvert=1);      # ouvert : dos retire, le bord suit la peau du fuselage et l'aile
    choix = [x for x in os.environ.get("KARMAN_CHOIX", "").split(",") if x]      # essais : ne construire que ces noms
    def met(f, nom, os_, libelle, ref, eclate=(0, 0, 0), atlas="B", densite=1.0, niv=0, **k):
        if not choix or any(x in nom for x in choix): L.append(dict(p=f(), nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=eclate, atlas=atlas, densite=densite, niv=niv, **k))
    for sg, c, cote in ((1, "G", "gauche"), (-1, "D", "droit")):
        met(lambda: carenage_avant(sg), "KARMAN_CARENAGE_AV_" + c, "FUSELAGE", "Carénage %s de raccord d'aile : nez devant l'aile et bande supérieure" % cote, "[M] [R]", (14 * sg, 2, 6), **NIV)
        met(lambda: carenage_dessous(sg), "KARMAN_CARENAGE_DESSOUS_" + c, "FUSELAGE", "Carénage %s de raccord d'aile : panneau du dessous, bombé au droit de la roue" % cote, "[M] [R]", (8 * sg, -14, 0), densite=.8, **NIV)
    met(lambda: carenage_arriere_g(), "KARMAN_CARENAGE_AR_G", "FUSELAGE", "Carénage gauche de raccord d'aile : partie arrière fixe, jusque sous le seuil de la porte de cabine", "[M] [P]", (14, -2, -4), **NIV)
    met(lambda: carenage_coin(), "KARMAN_COIN_CARENAGE", "PORTE_CABINE", "Coin arrière du carénage gauche, porté par la porte de cabine", "[M] [P]", (16, 0, -6), **NIV)
    met(lambda: carenage_arriere_d(), "KARMAN_CARENAGE_AR_D", "FUSELAGE", "Carénage droit de raccord d'aile : queue fixe, percée pour la porte à oxygène", "[M] [R]", (-14, -2, -6), **NIV)
    for sg, c, cote in ((1, "G", "gauche"), (-1, "D", "droit")):
        met(lambda: rondelles("KARMAN_VIS_" + c, places_bande(sg)), "KARMAN_VIS_" + c, "FUSELAGE", "Rondelles cuvettes des vis qui tiennent le carénage %s" % cote, "[M] [R]", (18 * sg, 3, 4), atlas="R", niv=2, ouvert=1)
        met(lambda: tetes_acier("KARMAN_VIS_TETES_" + c, places_bande(sg), z=.019), "KARMAN_VIS_TETES_" + c, "FUSELAGE", "Têtes en acier terni des vis du carénage %s, au fond de leur rondelle" % cote, "[M] [R]", (18 * sg, 3, 4), atlas="R", niv=1, ouvert=1)
        met(lambda: vis_dessous(sg), "KARMAN_VIS_DESSOUS_" + c, "FUSELAGE", "Vis affleurantes du dessous du carénage %s" % cote, "[R] [E]", (10 * sg, -18, 0), atlas="R", niv=1, ouvert=1)
    for sg, c, cote in ((1, "G", "gauche"), (-1, "D", "droit")):
        met(lambda: nervure(sg), "KARMAN_CARENAGE_NERVURE_" + c, "FUSELAGE", "Nervure de fermeture du carénage %s, au profil d'emplanture de l'aile (l'aile n'est pas montée)" % cote, "[R] [E]", (20 * sg, 0, 0), densite=1.1)
        met(lambda: nervure_ferrage(sg), "KARMAN_CARENAGE_RAIDISSEURS_" + c, "FUSELAGE", "Raidisseurs, cadres et rivets de la nervure de fermeture %s" % cote.replace("droit", "droite"), "[E]", (22 * sg, 0, 0), densite=1.1, niv=1, ouvert=1)
        for i, (n, lib) in enumerate((("AV", "avant"), ("AR", "arrière"))): met(lambda: ferrure(i, sg), "KARMAN_FERRURE_%s_%s" % (n, c), "FUSELAGE", "Ferrure d'attache %s de l'aile %s : chapes haute et basse du longeron" % (lib, cote.replace("droit", "droite")), "[R] [E]", (8 * sg, 0, 0), atlas="D")
        met(lambda: rails(sg), "KARMAN_RAILS_" + c, "FUSELAGE", "Rails à pattes où se vissent les carénages, côté %s" % cote, "[R]", (4 * sg, 2, 0), densite=.8, ouvert=1)
        met(lambda: peau_nue(sg), "KARMAN_PAROI_" + c, "FUSELAGE", "Paroi du fuselage sous le carénage : lisse, passages de l'aile et équerre triangulaire du nez, côté %s" % cote, "[R] [E]", (4 * sg, -2, 0), densite=.8, ouvert=1)
        met(lambda: tuyaux(sg), "KARMAN_TUYAUX_" + c, "FUSELAGE", "Conduites et faisceau de l'aile débranchés et bouchés, tresses de masse, côté %s" % cote, "[E]", (12 * sg, 4, 0), atlas="D", ouvert=1)
        met(lambda: ferrures_boulons(sg), "KARMAN_FERRURES_BOULONS_" + c, "FUSELAGE", "Boulons des semelles des ferrures d'aile, côté %s" % cote, "[R] [E]", (10 * sg, 0, 2), atlas="D", niv=1, ouvert=1)
    met(lambda: coin_interieur(), "KARMAN_COIN_NERVURES", "PORTE_CABINE", "Dessous du coin, noir : retour avant, bande sous la porte repliée sur le plancher, plancher percé d'un trou de purge et nervures", "[P] [E]", (10, 2, -6), atlas="P", densite=1.0, ouvert=1)
    met(lambda: rivets_coin(), "KARMAN_COIN_RIVETS", "PORTE_CABINE", "Petits rivets du dessous du coin", "[P]", (10, 2, -6), atlas="U", niv=2, ouvert=1)
    met(lambda: vis_coin(), "KARMAN_COIN_VIS", "PORTE_CABINE", "Vis du coin porté par la porte, et les six fixations claires de sa lèvre basse", "[M] [R]", (20, 0, -6), densite=1.3, niv=1, ouvert=1)
    met(lambda: cloison_g(), "KARMAN_CLOISON_G", "FUSELAGE", "Cloison noire qui ferme la partie fixe du carénage derrière la coupe de la porte, avec sa bavette derrière le mur", "[P] [E]", (8, 0, 0), atlas="P", densite=1.0)
    met(lambda: vis_joint_mur(), "KARMAN_VIS_JOINT_SEUIL", "FUSELAGE", "Vis de la bande noire sur laquelle s'appuie le coin de la porte", "[P]", (18, 2, -4), densite=1.2, niv=1, ouvert=1)
    met(feuillure_oxy, "KARMAN_OXY_FEUILLURE", "FUSELAGE", "Cadre d'appui de la porte à oxygène et nœuds fixes de sa charnière", "[E]", (-14, -1, -6), densite=.8)
    met(bouteille_oxy, "KARMAN_OXY_BOUTEILLE", "FUSELAGE", "Bouteille d'oxygène couchée dans la queue droite du carénage, avec ses colliers", "[O] [R] [E]", (-6, 0, 0), atlas="D", densite=.8)
    met(tete_oxy, "KARMAN_OXY_TETE", "FUSELAGE", "Tête de bouteille : robinet d'isolement, manomètre, prise de remplissage et contacteur", "[O] [E]", (-9, 0, -3), atlas="D", densite=1.4, ouvert=1)
    met(porte_oxy, "KARMAN_PORTE_OXY_PANNEAU", "KARMAN_PORTE_OXY", "Porte de service de l'oxygène, au bout du carénage droit", "[M] [R]", (-20, 3, -6), densite=1.2)
    met(porte_oxy_ferrures, "KARMAN_PORTE_OXY_FERRURES", "KARMAN_PORTE_OXY", "Serrure ronde et charnière de la porte à oxygène", "[M] [E]", (-22, 2, -6), densite=1.4, ouvert=1)
    for sg, c, cote in ((1, "G", "gauche"), (-1, "D", "droit")): met(lambda: purge(sg), "KARMAN_PURGE_" + c, "FUSELAGE", "Purge de réservoir à l'emplanture, repérée en rouge, côté %s" % cote, "[R]", (8 * sg, -20, 0), densite=1.2, niv=1, ouvert=1)
    return L
