# -*- coding: utf-8 -*-
"""cuirs.py : les formes tendues de cuir du siege (assise, dossier, appuie-tete, coque arriere), en nappes S(t, q). Repere S, mm (voir noyau.py).

Cotes tirees des photos : 01d (guide 2025, camera calee a 2,5 px), EB237653 (camera F), 2206t_tbm_03 et _04 (profils), tayZ a 461 s (arriere).
Le dossier est decrit dans son repere incline D : X, h (le long du dos, 0 a l'axe de basculement), f (vers l'avant) ; pose_dossier() le met dans S."""
import numpy as np
from noyau import *

AXE_X = 12.3                                              # axe du siege, pouces H (a gauche +, a droite -)
PIVOT = np.array([0.0, -137.0, -75.0])                    # axe de basculement du dossier (X, Y, Z) dans S
INCLINE = 11.5                                            # inclinaison du dossier au repos, degres
SOL = -396.2                                              # dessus du plancher, y = -15,6 pouces


def bez(p0, p1, p2, p3, x):
    y = 1 - x; return y ** 3 * p0 + 3 * y * y * x * p1 + 3 * y * x * x * p2 + x ** 3 * p3


def coupe(q, c, W, s, puff, g, xm, pente=.9, k1=.66, k2=.50, bas=0.0, bourre=1.0, ruban=11.0):
    """Section en travers : q en [0,1] panneau central, [1,2] bourrelet, [2,3] ruban. Rend (X, N) ; N = 0 a la crete du bourrelet.
    c : demi-largeur du panneau central ; W : demi-largeur ; s : profondeur de la couture sous la crete ; puff : bombe du panneau central ; g : descente jusqu'au ruban ; xm : crete, en part du bourrelet."""
    q = np.abs(q); X = np.zeros(np.broadcast(q, c).shape); N = np.zeros_like(X); q, c, W, s, puff, g, xm, bas = np.broadcast_arrays(q, c, W, s, puff, g, xm, bas)
    a = q <= 1; X = np.where(a, c * q, X); N = np.where(a, -s - bas * (1 - q ** 2) + puff * (1 - q ** 4), N)
    m = c + xm * (W - c); x = np.clip((q - 1) * 2, 0, 1); b = (q > 1) & (q <= 1.5); X = np.where(b, bez(c, c + .20 * (m - c), c + .55 * (m - c), m, x), X); N = np.where(b, bez(-s, -s + pente * s, 0 * s, 0 * s, x), N)
    x = np.clip((q - 1.5) * 2, 0, 1); b = (q > 1.5) & (q <= 2); X = np.where(b, bez(m, m + k1 * (W - m), W + 0 * m, W, x), X); N = np.where(b, bez(0 * g, 0 * g, -g + k2 * g, -g, x), N)
    r = np.clip(q - 2, 0, 1); b = q > 2; creux = lisse(r, .05, .23) * (1 - lisse(r, .77, .95)); X = np.where(b, W - 1.5 * creux, X); N = np.where(b, -g - ruban * r, N); return X, N


class Coussin:
    """Volume de cuir : profil de crete E dans le plan de cote (z, y), section variable, flancs entre le ruban et un contour interieur."""
    ruban = 11.0

    def __init__(s, E, c, W, prof, puff, g, xm, bas, dedans, corr, flanc=2.5, sens=1):
        s.sens = sens; s.E, s.c, s.W, s.s, s.puff, s.g, s.xm, s.bas = Courbe(E), c, W, prof, puff, g, xm, bas; s.L = s.E.L; fin = s.E.P(s.L) - (float(g(1.0)) + s.ruban) * s.E.N(s.L) * sens; s.I = Courbe(list(dedans[:-1]) + [tuple(fin)], lisse_=False); s.corr = pch(*corr(s)); s.flanc_b = flanc

    def section(s, t, q):
        x = t / s.L; return coupe(q, s.c(x), s.W(x), s.s(x), s.puff(x), s.g(x), s.xm(x), bas=s.bas(x), ruban=s.ruban)

    def dessus(s, t, q):
        """Peau du dessus, q de -3 a 3 (negatif : cote allee)."""
        t, q = np.broadcast_arrays(np.asarray(t, float), np.asarray(q, float)); X, N = s.section(t, q); P, n = s.E.P(t), s.E.N(t) * s.sens; return np.stack([np.sign(q) * X, P[..., 1] + N * n[..., 1], P[..., 0] + N * n[..., 0]], -1)

    def bord(s, t):
        """Bas du ruban, dans le plan de cote (z, y)."""
        x = np.asarray(t, float) / s.L; return s.E.P(t) - (s.g(x) + s.ruban)[..., None] * s.E.N(t) * s.sens

    def flanc(s, t, w):
        """Flanc plat entre le ruban (w = 0) et le contour interieur (w = 1), cote exterieur."""
        t, w = np.broadcast_arrays(np.asarray(t, float), np.asarray(w, float)); O, I = s.bord(t), s.I.P(s.corr(t)); d = np.linalg.norm(I - O, axis=-1); m = w * d; p = O + (I - O) * w[..., None]
        X = s.W(t / s.L) - 1.2 * (1 - np.exp(-(m / 3.0) ** 2)) + s.flanc_b * np.sin(np.pi * np.clip(w, 0, 1)) ** .7 * np.clip(d / 60, 0, 1) - 4.0 * lisse(m, np.maximum(d - 7, .3 * d), np.maximum(d, 1e-3)) * np.clip(d / 20, 0, 1); return np.stack([X, p[..., 1], p[..., 0]], -1)


# ------------------------------------------------------------------ assise
Z_ARR = -.5                                               # bord arriere de l'assise


def assise():
    """Commence contre le dossier (z = 0) : 395 mm d'assise visible, comme sur 2206t_tbm_03."""
    E = [(Z_ARR, -107.0), (60, -102.0), (130, -96.8), (200, -92.8), (258, -91), (306, -95.5), (346, -110.5), (376, -138), (392, -173), (394.5, -212), (384, -254), (362, -296), (332, -330)]
    I = [(Z_ARR, -203), (276, -199), (286, -200.5), (293.5, -205), (298, -212.5), (299.5, -222), (303, -270), (305.5, -309)]
    z = lambda s, v, de=0: s.E.abscisse(0, v, de)
    def corr(s):
        L = s.L; return [0, z(s, 60), z(s, 150), z(s, 240), z(s, 306), z(s, 376), s.E.abscisse(1, -212), s.E.abscisse(1, -254), L], [0, s.I.abscisse(0, 60), s.I.abscisse(0, 150), s.I.abscisse(0, 226), s.I.abscisse(0, 268), s.I.abscisse(0, 291), s.I.abscisse(1, -214), s.I.abscisse(1, -250), s.I.L]
    LL = Courbe(E); k = lambda v: LL.abscisse(0, v) / LL.L           # l'assise s'amincit vers l'avant : elle passe la console (siege avance de 70 mm) et l'extincteur de la paroi droite
    return Coussin(E, c=pch([0, .22, .40, .56, .71, 1], [96, 93, 89, 86, 83.5, 78]), W=pch([0, k(70), k(125), k(200), k(270), k(332), .70, .82, 1], [214, 218.5, 218.8, 215.5, 210.5, 205, 203.5, 202, 197]), prof=pch([0, .2, .42, .62, .82, 1], [17, 16, 14, 11, 10, 9]),
                   puff=pch([0, .42, .64, 1], [3.0, 3.0, 4.5, 4.0]), g=pch([0, .3, .55, .71, 1], [27, 27, 29, 29, 25]), xm=pch([0, .3, .55, .71, 1], [.50, .50, .40, .38, .42]), bas=pch([0, .15, .35, .55, 1], [10, 10, 6, 1, 0]), dedans=I, corr=corr)


# ------------------------------------------------------------------ dossier (repere incline D : z = f, y = h)
def dossier():
    E = [(48, -30), (72, 8), (86, 62), (87, 120), (82, 200), (74, 290), (67, 380), (62, 460), (54, 530), (36, 580), (4, 608), (-36, 616.5), (-68, 612.5), (-87, 601)]      # la crete roule vers l'arriere : le bout de l'epaule est arrondi
    I = [(-52, -30), (-56, 40), (-62, 200), (-68, 330), (-74, 450), (-80, 540), (-84, 572), (-88, 580)]
    h = lambda s, v: s.E.abscisse(1, v)
    def corr(s):
        return [0, h(s, 62), h(s, 200), h(s, 380), h(s, 530), h(s, 580), h(s, 608), s.L], [0, s.I.abscisse(1, 62), s.I.abscisse(1, 200), s.I.abscisse(1, 365), s.I.abscisse(1, 480), s.I.abscisse(1, 515), s.I.abscisse(1, 545), s.I.L]
    LL = Courbe(E); k = lambda v: LL.abscisse(1, v) / LL.L; H = [k(-29), k(62), k(120), k(200), k(290), k(380), k(460), k(530), k(580), k(608), 1]
    return Coussin(E, c=pch(H, [70, 76, 80, 89, 101, 110, 106, 97, 91, 88, 86]), W=pch(H, [205, 215, 218, 219, 215, 206, 193, 176, 163, 154, 148]), prof=pch(H, [8, 13, 22, 26, 26, 24, 20, 15, 11, 8, 6]), puff=pch(H, [4, 4, 5, 6, 6, 5, 5, 4, 3, 3, 3]),
                   g=pch(H, [28, 30, 31, 31, 31, 30, 29, 28, 27, 25, 8]), xm=pch(H, [.45, .45, .45, .46, .47, .48, .48, .46, .42, .40, .40]), bas=pch(H, [0, 0, 4, 9, 10, 8, 5, 2, 0, 0, 0]), dedans=I, corr=corr, sens=-1)


def pose_dossier(P, incline=INCLINE):
    """Repere incline D (X, h, f) -> S."""
    P = np.asarray(P, float); a = np.radians(incline); c, s = np.cos(a), np.sin(a); return np.stack([P[..., 0] + PIVOT[0], PIVOT[1] + P[..., 1] * c + P[..., 2] * s, PIVOT[2] - P[..., 1] * s + P[..., 2] * c], -1)


# ------------------------------------------------------------------ coque arriere : deux pans et une arete centrale en pyramide qui monte dans l'appuie-tete
class Coque:
    def __init__(s, d):
        s.d = d; s.h0, s.h1 = -30.0, 580.0; s.W = lambda h: d.W(np.interp(h, d.E.q[:, 1], d.E.s) / d.L); s.bord = pch(d.I.q[::50, 1], d.I.q[::50, 0])
        s.haut = pch([200, 330, 450, 560, 640, 700], [150, 128, 96, 60, 36, 24])      # demi-largeur de l'arete centrale

    def S(s, h, x):
        """x de -1 a 1 en travers ; dos de la coque (f negatif)."""
        h, x = np.broadcast_arrays(np.asarray(h, float), np.asarray(x, float)); W = s.W(h) - 5.0; X = W * x; b = s.bord(h); r = s.haut(h); d = np.abs(X); saillie = 22 + 6 * lisse(h, 150, 420); bom = 14 * (1 - np.abs(x) ** 2.6)
        a = 1 - lisse(d, r * .72, r * 1.16); f = b - bom - (saillie - 14) * a * lisse(h, -30, 120); return np.stack([X, h, f], -1)


# ------------------------------------------------------------------ appuie-tete
class AppuieTete:
    """Bande principale (devant, dessus, dos) entre deux coutures, et deux joues bombees."""

    def __init__(s):
        s.H = Courbe([(34, 573), (62, 573), (84, 578), (95, 593), (96, 618), (86, 652), (66, 686), (34, 712), (-6, 723), (-46, 716), (-78, 694), (-97, 660), (-104, 622), (-103, 592), (-94, 575), (-74, 570), (-44, 570)]); s.L = s.H.L; s.O = np.array([-4.0, 640.0])
        s.xs = 88.0; s.xm = 136.0

    def boucle(s, t):
        """Contour ferme : le long de la bande puis le dessous. t en [0, 1] : bande de 0 a .86, dessous ensuite."""
        t = np.asarray(t, float) % 1.0; a = s.H.P(np.minimum(t / .86, 1) * s.L); k = np.clip((t - .86) / .14, 0, 1)[..., None]; b = s.H.P(np.array(s.L)) * (1 - k) + s.H.P(np.array(0.0)) * k; return np.where((t <= .86)[..., None], a, b)

    def demi(s, h):
        """Demi-largeur de la bande suivant la hauteur (le dome se resserre vers le haut)."""
        return s.xs - 16 * lisse(h, 650, 724) - 5 * lisse(h, 610, 572)

    def bande(s, t, x):
        t, x = np.broadcast_arrays(np.asarray(t, float), np.asarray(x, float)); p = s.boucle(t); d = s.demi(p[..., 1]); n = u(p - s.O); b = 5.0 * (1 - np.abs(x) ** 2.0); q = p + n * b[..., None]; bas = lisse(p[..., 1], 618, 578) * lisse(p[..., 0], 0, 30); return np.stack([d * x + 6.0 * np.sin(np.pi * x) * bas, q[..., 1], q[..., 0]], -1)

    def joue(s, a, t):
        """Joue exterieure : a = pi/2 a la couture, 0 au centre ; t sur le contour."""
        a, t = np.broadcast_arrays(np.asarray(a, float), np.asarray(t, float)); r, k = np.sin(a), np.cos(a); p = s.boucle(t); d = s.demi(p[..., 1]); O = s.O + np.array([0.0, -8.0]); q = O + (p - O) * r[..., None]; X = d * r ** 2 + s.xs * (1 - r ** 2) + (s.xm - s.xs) * k; return np.stack([X, q[..., 1], q[..., 0]], -1)


# ------------------------------------------------------------------ accoudoir (repere propre : l le long du bras depuis la charniere, e l'epaisseur vers le haut, X en travers)
class Accoudoir:
    """Bras rembourre : une bande de cuir fait le tour (dessus, bout, dessous, charniere), deux joues presque plates."""
    demi = 21.0; bomb = 5.0

    def __init__(s):
        s.H = Courbe([(-22, 0), (-15.6, 15.6), (0, 22), (60, 23.5), (150, 24.5), (240, 23.5), (286, 22.5), (302, 19.5), (309, 11), (310, 0), (309, -9), (302, -16.5), (286, -19), (240, -20.4), (150, -21), (60, -22), (0, -22), (-15.6, -15.6), (-22, 0)]); s.L = s.H.L

    def bande(s, t, x):
        t, x = np.broadcast_arrays(np.asarray(t, float), np.asarray(x, float)); p = s.H.P(t % s.L); n = s.H.N(t % s.L); q = p + n * (1.6 * (1 - np.abs(x) ** 2.4))[..., None]; return np.stack([s.demi * x, q[..., 1], q[..., 0]], -1)

    def joue(s, t, w):
        """Echelle entre le bord du dessus (w = 0) et celui du dessous (w = 1) ; t de 0 (charniere) a 1 (bout)."""
        t, w = np.broadcast_arrays(np.asarray(t, float), np.asarray(w, float)); m = s.H.abscisse(1, 0.0, 150.0); A, B = s.H.P(t * m), s.H.P(s.L - t * (s.L - m)); d = np.linalg.norm(B - A, axis=-1); p = A + (B - A) * w[..., None]; e = np.minimum(w, 1 - w) * d; r = 7.0; x = s.demi + s.bomb * np.sqrt(np.clip(1 - (1 - np.clip(e / r, 0, 1)) ** 2, 0, 1)) * np.clip(d / 24, 0, 1); return np.stack([x, p[..., 1], p[..., 0]], -1)
