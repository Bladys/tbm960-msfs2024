# -*- coding: utf-8 -*-
"""cuirs.py : les formes tendues de cuir du siege (assise, dossier, appuie-tete, coque arriere), en nappes S(t, q). Repere S, mm (voir noyau.py).

Cotes tirees des photos : 01d (guide 2025, camera calee a 2,5 px), EB237653 (camera F), 2206t_tbm_03 et _04 (profils), tayZ a 461 s (arriere).
Le dossier est decrit dans son repere incline D : X, h (le long du dos, 0 a l'axe de basculement), f (vers l'avant) ; pose_dossier() le met dans S."""
import math
import numpy as np
from noyau import *

AXE_X = 12.3                                              # axe du siege, pouces H (a gauche +, a droite -)
PIVOT = np.array([0.0, -137.0, -75.0])                    # axe de basculement du dossier (X, Y, Z) dans S
INCLINE = 11.5                                            # inclinaison du dossier au repos, degres
SOL = -396.2                                              # dessus du plancher, y = -15,6 pouces


def bez(p0, p1, p2, p3, x):
    y = 1 - x; return y ** 3 * p0 + 3 * y * y * x * p1 + 3 * y * x * x * p2 + x ** 3 * p3


BANDE, RANG = 20.0, 3.5                                   # bande cousue au bord du bourrelet : un rang de points a 3,5 mm de chaque bord (13 mm d'un rang a l'autre), le ruban de 4,6 mm au milieu (siege pilote de F-HAHF)
LV = 4.6                                                  # demi-largeur du creux que tire un rang de points


def coupe(q, c, W, s, puff, g, xm, bas, levre, pente, creux):
    """Section en travers : |q| de 0 a 1 panneau central, 1 a 2 bourrelet, 2 a 3 bande du ruban. Rend (X, N) ; N = 0 a la crete du bourrelet.
    c, W : demi-largeurs du panneau et du bas de la bande ; s : profondeur de la couture sous la crete ; puff : bombe du panneau ; g : descente jusqu'a la bande ; xm : place de la crete ; bas : creux du milieu ;
    levre : arrondi du cuir qui plonge dans la couture ; pente : angle de la bande avec le flanc (radians) ; creux : profondeur du pli sous chaque rang de points."""
    q = np.abs(q); q, c, W, s, puff, g, xm, bas, levre, pente, creux = np.broadcast_arrays(q, c, W, s, puff, g, xm, bas, levre, pente, creux); X = np.zeros(q.shape); N = np.zeros(q.shape); sp, cp = np.sin(pente), np.cos(pente); E = W - BANDE * sp
    a = q <= 1; X = np.where(a, c * q, X); N = np.where(a, -s + levre * (1 - np.exp(-(1 - np.minimum(q, 1)) * c / 7.0)) - bas * (1 - q ** 2) + puff * (1 - q ** 4), N)
    m = c + xm * (E - c); x = np.clip((q - 1) * 2, 0, 1); b = (q > 1) & (q <= 1.5); X = np.where(b, bez(c, c + .12 * (m - c), c + .52 * (m - c), m, x), X); N = np.where(b, bez(-s, -s + .66 * s, 0 * s, 0 * s, x), N)
    x = np.clip((q - 1.5) * 2, 0, 1); b = (q > 1.5) & (q <= 2); X = np.where(b, bez(m, m + .62 * (E - m), E - .55 * g * sp, E, x), X); N = np.where(b, bez(0 * g, 0 * g, -g + .55 * g * cp, -g, x), N)
    b = q > 2; X = np.where(b, E + BANDE * sp * (q - 2), X); N = np.where(b, -g - BANDE * cp * (q - 2), N)
    d = np.where(b, BANDE * (q - 2), (q - 2) * (E - c)); v = np.where(q > 1.3, creux * (np.exp(-((d - RANG) / LV) ** 2) + np.exp(-((d - BANDE + RANG) / LV) ** 2)), 0); return X - v * cp, N - v * sp


class Coussin:
    """Volume de cuir. E : crete des bourrelets dans le plan de cote (z, y) ; sections S aux abscisses T de E ; flancs bombes entre la bande du ruban et le contour interieur, bord du bas roule.
    sens : +1 si l'exterieur est a gauche du parcours de E. bout : (rayon, chute de plus au milieu) dont le debut du coussin s'arrondit. sillons, fronces, plis : ce que les coutures font au cuir, fonctions (t, q) en mm ; la maille suit les sillons et une part des fronces, la planche de relief porte tout."""
    PART = .55                                            # part des fronces suivie par la maille

    def __init__(s, E, T, S, dedans, corr, flanc=(7.5, 7.0, 22.0), sens=1, sillons=None, fronces=None, plis=None, bout=None, creux=1.25):
        s.E = Courbe(E); s.L = s.E.L; s.sens = sens; T = [r(s.E) if callable(r) else r for r in T]; s.T_ = T; F = lambda k: pch(T, S[k]); s.c, s.W, s.s, s.puff, s.g, s.xm, s.bas, s.levre = (F(k) for k in ("c", "W", "s", "puff", "g", "xm", "bas", "levre")); s.pente = pch(T, np.radians(S["pente"])); s.creux = creux
        s.bombe, s.roule, s.ampleur = flanc; s.bout = bout; nul = lambda t, q: 0.0; s.sillons, s.fronces, s.plis = sillons or nul, fronces or nul, plis or nul; s.chute = lambda t: s.g(t) + BANDE * np.cos(s.pente(t))
        fin = s.E.P(s.L) - float(s.chute(s.L)) * s.E.N(s.L) * sens; s.I = Courbe(list(dedans[:-1]) + [tuple(fin)], lisse_=False); s.corr = pch(*corr(s)); s._champ()

    def _champ(s):
        """Distances aux deux bords du flanc sur une grille de 1 mm, et bombe du flanc : une seule surface, sans facette."""
        from scipy.spatial import cKDTree
        from scipy.ndimage import gaussian_filter
        O, I = s.bord(np.linspace(0, s.L, 6000)), s.I.P(np.linspace(0, s.I.L, 6000)); a = np.vstack([O, I]); s.z0 = a.min(0) - 8; n = np.ceil(a.max(0) + 9 - s.z0).astype(int); G = np.stack(np.meshgrid(np.arange(n[0]), np.arange(n[1]), indexing="ij"), -1) + s.z0; g = G.reshape(-1, 2); D = [cKDTree(C).query(g)[0] for C in (O, I)]
        B = np.vstack([O, I[::-1]])[::20]; B2 = np.roll(B, -1, 0); c = np.zeros(len(g), bool)
        for (x0, y0), (x1, y1) in zip(B, B2): c ^= ((y0 > g[:, 1]) != (y1 > g[:, 1])) & (g[:, 0] < (x1 - x0) * (g[:, 1] - y0) / (y1 - y0 + 1e-12) + x0)
        D[0], D[1] = np.where(~c & (D[0] < D[1]), -D[0], D[0]), np.where(~c & (D[1] <= D[0]), -D[1], D[1]); K = np.stack([gaussian_filter(d.reshape(n), 1.0, mode="nearest") for d in D], -1); m, dI = np.maximum(K[..., 0], 0), np.maximum(K[..., 1], 0)
        h = s.bombe * (1 - np.exp(-(m / s.ampleur) ** 2)) * (1 - np.exp(-(dI / 18.0) ** 2)) * lisse(m + dI, 8, 48); w = lisse(np.minimum(m, dI), 3, 20); h = h * (1 - w) + gaussian_filter(h, 8.0, mode="nearest") * w; s.champ = np.concatenate([K, h[..., None]], -1)

    def distances(s, p):
        """Distances (mm) aux deux bords du flanc et bombe, lues par spline cubique (deux derivees continues)."""
        from scipy.ndimage import map_coordinates
        x = np.clip(p - s.z0, 1.0, np.array(s.champ.shape[:2]) - 2.001); r = [map_coordinates(s.champ[..., i], [x[..., 0].ravel(), x[..., 1].ravel()], order=3, prefilter=False, mode="nearest").reshape(x.shape[:-1]) for i in range(3)]; return np.maximum(r[0], 0), np.maximum(r[1], 0), r[2]

    def dessus(s, t, q, vagues=1):
        """Peau du dessus, q de -3 a 3 (negatif : cote allee). vagues : 0 cuir tendu, 1 ce que la maille suit, 2 tout."""
        t, q = np.broadcast_arrays(np.asarray(t, float), np.asarray(q, float)); X, N = coupe(q, s.c(t), s.W(t), s.s(t), s.puff(t), s.g(t), s.xm(t), s.bas(t), s.levre(t), s.pente(t), s.creux); a = np.abs(q)
        if s.bout: R, e = s.bout; k = np.sqrt(np.clip(1 - np.clip(1 - t / R, 0, 1) ** 2, 0, 1)); N = np.where(a < 2, N * k - (s.g(t) + e * lisse(a, 2.0, 1.35)) * (1 - k), N)
        if vagues: N = N + s.sillons(t, q) + s.fronces(t, q) * (s.PART if vagues == 1 else 1.0)
        if vagues > 1: N = N + s.plis(t, q)
        P, n = s.E.P(t), s.E.N(t) * s.sens; return np.stack([np.sign(q) * X, P[..., 1] + N * n[..., 1], P[..., 0] + N * n[..., 0]], -1)

    def bord(s, t):
        """Bas de la bande, dans le plan de cote (z, y)."""
        t = np.asarray(t, float); return s.E.P(t) - s.chute(t)[..., None] * s.E.N(t) * s.sens

    def flanc(s, t, w):
        """Flanc entre la bande (w = 0) et le contour interieur (w = 1), cote exterieur."""
        t, w = np.broadcast_arrays(np.asarray(t, float), np.asarray(w, float)); k = np.clip(w, 0, 1); O, I = s.bord(t), s.I.P(s.corr(t)); p = O + (I - O) * k[..., None]; m, dI, h = s.distances(p); d0 = np.linalg.norm(I - O, axis=-1); z = lisse(d0, 14, 5); m, dI, h = m * (1 - z) + k * d0 * z, dI * (1 - z) + (1 - k) * d0 * z, h * (1 - z); m, dI = np.where(k <= 0, 0, m), np.where(k >= 1, 0, dI); d = m + dI; r = np.minimum(s.roule, .24 * d); pe = s.pente(t)
        X = s.W(t) + np.where(k <= 0, 0, h) + np.tan(pe) * 7.0 * (1 - np.exp(-m / 7.0)) * (1 - np.exp(-(dI / 18.0) ** 2)) * lisse(d, 8, 48); e = np.clip(1 - dI / np.maximum(r, 1e-6), 0, 1); X = X - r * (1 - np.sqrt(np.clip(1 - e * e, 0, 1)))
        v = s.creux * (np.exp(-((m + RANG) / LV) ** 2) + np.exp(-((m + BANDE - RANG) / LV) ** 2)); p = p - (v * np.sin(pe))[..., None] * s.E.N(t) * s.sens; return np.stack([X - v * np.cos(pe), p[..., 1], p[..., 0]], -1)


# ------------------------------------------------------------------ ce que les coutures font au cuir
def _ou(i, v, de=0.0): return lambda E: E.abscisse(i, v, de)


def fronces_coin(E, t0, t1, graine, n, amp, portee):
    """Fronces d'un coin : cretes rondes separees par des sillons vifs, qui partent du rang de points et meurent sur le bourrelet. Rend f(t, distance au rang en mm) -> hauteur, et les abscisses des sillons."""
    g = np.random.default_rng(graine); pas = 1 + .60 * (g.random(n) - .5); S = t0 + (t1 - t0) * np.r_[0, np.cumsum(pas)] / pas.sum(); H = amp * np.sin(np.pi * (np.arange(n) + .7) / (n + .4)) ** .50 * (.65 + .70 * g.random(n)); P = portee * (.60 + .75 * g.random(n)); B = np.cumsum(g.random(n + 1) - .5); B = .13 * (B - B.mean()) / max(np.abs(B - B.mean()).max(), 1e-6)
    def f(t, d):
        t, d = np.broadcast_arrays(np.asarray(t, float), np.asarray(d, float)); d = np.maximum(d, 0); h = np.zeros(t.shape); C = lambda i: S[i] + B[i] * d * (1 if 0 < i < n else 0)
        for i in range(n): a, b = C(i), C(i + 1); x = (t - a) / np.maximum(b - a, 1.0); m = (x > 0) & (x < 1); h = h + np.where(m, H[i] * np.sin(np.pi * np.clip(x, 0, 1)) * (.40 + .60 * lisse(d, 0, 10)) * (1 - lisse(d, .30 * P[i], P[i])), 0)
        return h
    return f, S


def pli_vif(x, y, P, larg, haut):
    """Un pli pince : fil d'une ligne brisee P (x, y), sillon net d'un cote, bourrelet rond de l'autre, qui s'efface aux deux bouts."""
    P = np.asarray(P, float); best = np.full(np.broadcast(x, y).shape, 1e9); si = np.zeros(best.shape); ab = np.zeros(best.shape); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for i in range(len(P) - 1):
        d = P[i + 1] - P[i]; l = np.linalg.norm(d); d = d / l; k = np.clip((x - P[i, 0]) * d[0] + (y - P[i, 1]) * d[1], 0, l); ex, ey = x - P[i, 0] - k * d[0], y - P[i, 1] - k * d[1]; r = np.hypot(ex, ey); g = r < best; best = np.where(g, r, best); si = np.where(g, np.sign(ex * -d[1] + ey * d[0]), si); ab = np.where(g, (L[i] + k) / L[-1], ab)
    d = best * si; e = np.sin(np.pi * np.clip(ab, 0, 1)) ** .7; w = larg * (.6 + .4 * e); return haut * e * (.95 * np.exp(-((d - .9 * w) / (1.1 * w)) ** 2) - 1.25 * np.exp(-(np.maximum(-d, 0) / (.75 * w)) ** 2 - (np.maximum(d, 0) / (.28 * w)) ** 2))


# ------------------------------------------------------------------ assise
Z_ARR = -.5                                               # bord arriere de l'assise
Z_TRAVERS = 235.0                                         # couture qui traverse le panneau central


def assise():
    """Commence contre le dossier (z = 0) : 395 mm d'assise visible, comme sur 2206t_tbm_03. Flancs compris, 213 mm de demi-largeur au dossier et 203 devant : 4 mm de jour avec la garniture basse de la porte pilote refaite, siege tout avance (essai_porte.py)."""
    E = [(Z_ARR, -107.0), (60, -102.0), (130, -96.8), (200, -92.8), (258, -91), (306, -95.5), (346, -110.5), (376, -138), (392, -173), (394.5, -212), (384, -254), (362, -296), (332, -330)]
    I = [(Z_ARR, -203), (276, -199), (286, -200.5), (293.5, -205), (298, -212.5), (299.5, -222), (303, -270), (305.5, -309)]; dev = 320.0; z = lambda s, v: s.E.abscisse(0, v)
    def corr(s):
        L = s.L; return [0, z(s, 60), z(s, 150), z(s, 240), z(s, 306), z(s, 376), s.E.abscisse(1, -212, dev), s.E.abscisse(1, -254, dev), L], [0, s.I.abscisse(0, 60), s.I.abscisse(0, 150), s.I.abscisse(0, 226), s.I.abscisse(0, 268), s.I.abscisse(0, 291), s.I.abscisse(1, -214), s.I.abscisse(1, -250), s.I.L]
    T = [0.0, _ou(0, 60), _ou(0, 110), _ou(0, 160), _ou(0, 210), _ou(0, 258), _ou(0, 306), _ou(1, -138, dev), _ou(1, -212, dev), _ou(1, -254, dev), lambda E_: E_.L]
    S = dict(W=[205.0, 202.6, 199.0, 196.6, 195.2, 194.6, 194.4, 193.4, 192.4, 191.4, 188.5], c=[96, 94.5, 93, 91, 88.5, 86.5, 84.5, 83, 81, 79.5, 78], s=[13, 18.5, 20, 19, 16.5, 14, 12, 10.5, 10, 9.5, 9], puff=[2.5, 3.2, 3.5, 3.7, 4.0, 4.4, 4.8, 5.0, 4.6, 4.2, 4.0], bas=[5, 10.5, 11.5, 9.5, 6, 3, 1, 0, 0, 0, 0],
             g=[16, 16, 16, 16, 16.4, 17, 17.6, 18, 17.5, 16.5, 14], xm=[.50, .50, .49, .48, .47, .45, .43, .42, .42, .42, .44], levre=[2, 2.6, 3, 3, 3, 3, 3, 3, 3, 2.6, 2], pente=[18, 20, 22, 22, 22, 22, 22, 21, 20, 18, 14])
    E0 = Courbe(E); tc = E0.abscisse(0, Z_TRAVERS); fr, sil = fronces_coin(E0, E0.abscisse(0, 292), E0.abscisse(1, -238, dev), 960, 13, 2.4, 50.0); X_ = pch(np.array([r(E0) if callable(r) else r for r in T]), np.array(S["W"]) - 7.0 - np.array(S["c"]))       # developpe du bourrelet
    def sillons(t, q): a = np.abs(q); return np.where(a <= 1, -2.6 * np.exp(-np.abs(t - tc) / 6.5) * (1 - .3 * np.minimum(a, 1) ** 6), 0)
    def fronces(t, q): a = np.abs(q); return np.where((a > 1) & (a <= 2), fr(t, (2 - a) * X_(t) * 1.08), 0) * lisse(a, 2.0, 1.965)
    def plis(t, q):                                       # deux plis pinces au bout arriere du bourrelet, la ou le dossier le serre (cible) ; plis souples tires par le coin avant et par le milieu
        t, q = np.broadcast_arrays(np.asarray(t, float), np.asarray(q, float)); a = np.abs(q); x = (a - 1) * X_(t); m = (a > 1) & (a <= 2); h = np.zeros(t.shape)
        if m.any():
            x_, t_ = x[m], t[m]; k = pli_vif(t_, x_, [(20, 62), (44, 66), (72, 74), (104, 86)], 6.0, 1.9) + pli_vif(t_, x_, [(16, 38), (34, 36), (58, 30)], 5.0, 1.1)
            for tt, x0, x1, dt, l, h_ in ((132, 88, 34, 26, 9, .42), (176, 90, 44, 30, 11, .36), (226, 92, 40, 24, 10, .40), (262, 90, 30, 18, 9, .46)): r = np.clip((x0 - x_) / (x0 - x1), 0, 1); d = t_ - tt - dt * r ** 1.3; k = k + h_ * np.sin(np.pi * np.clip((x0 + 4 - x_) / (x0 - x1 + 8), 0, 1)) * (np.exp(-(d / l) ** 2) - .8 * np.exp(-((d + 1.4 * l) / (.8 * l)) ** 2))
            h[m] = k * lisse(a[m], 1.985, 1.93)
        return h
    c = Coussin(E, T, S, I, corr, (7.5, 7.0, 22.0), 1, sillons, fronces, plis, (17.0, 5.0)); c.t_couture, c.t_sillons, c.dev = tc, sil, X_; return c


# ------------------------------------------------------------------ dossier (repere incline D : z = f, y = h)
H_REINS, H_TRAVERS, H_ARC = 104.0, 432.0, 372.0           # couture des reins ; couture en travers du panneau ; depart de la couture en arc du bourrelet


def dossier():
    E = [(48, -30), (72, 8), (86, 62), (87, 120), (82, 200), (74, 290), (67, 380), (62, 460), (54, 530), (36, 580), (4, 608), (-36, 616.5), (-68, 612.5), (-87, 601)]      # la crete roule vers l'arriere : le bout de l'epaule est arrondi
    I = [(-52, -30), (-56, 40), (-62, 200), (-68, 330), (-74, 450), (-80, 540), (-84, 572), (-88, 580)]; h = lambda s, v: s.E.abscisse(1, v)
    def corr(s):
        return [0, h(s, 62), h(s, 200), h(s, 380), h(s, 530), h(s, 580), h(s, 608), s.L], [0, s.I.abscisse(1, 62), s.I.abscisse(1, 200), s.I.abscisse(1, 365), s.I.abscisse(1, 480), s.I.abscisse(1, 515), s.I.abscisse(1, 545), s.I.L]
    T = [_ou(1, v) for v in (-29, 62, 120, 200, 290, 380, 460, 530, 580, 608)] + [lambda E_: E_.L]
    S = dict(W=[200, 209.6, 212.6, 214, 210.6, 202, 189.6, 172.8, 160, 151, 145.5], c=[70, 76, 80, 89, 101, 110, 106, 97, 91, 88, 86], s=[8, 13, 21, 25, 25, 23, 19, 15, 11, 8, 6], puff=[4, 4, 5, 6, 6, 5, 5, 4, 3, 3, 3], bas=[0, 0, 4, 9, 10, 8, 5, 2, 0, 0, 0],
             g=[18, 18.5, 19, 19, 19, 18.5, 18, 17.5, 16, 14, 7], xm=[.45, .45, .45, .46, .47, .48, .48, .46, .42, .40, .40], levre=[1.5, 2, 2.8, 3, 3, 3, 3, 2.6, 2, 1.5, 1], pente=[24, 27, 28, 28, 28, 28, 27, 25, 22, 18, 12])
    E0 = Courbe(E); t1, t2, tm = E0.abscisse(1, H_REINS), E0.abscisse(1, H_TRAVERS), E0.abscisse(1, H_ARC); X_ = pch(np.array([r(E0) for r in T]), np.array(S["W"]) - 9.0 - np.array(S["c"]))
    def reins(t, k): return t - (t1 - 10 * np.sin(np.pi * np.clip(k, 0, 1)))      # couture des reins, un peu creusee sur les bourrelets
    def arc(t, k):
        """Distance signee (mm) a la couture en arc qui traverse le bourrelet, du plus large du panneau central au ruban (photo aopa04)."""
        return (t - (tm + 62 * k - 34 * np.sin(np.pi * k) * (1 - .3 * k))) / np.sqrt(1 + ((62 - 34 * np.pi * np.cos(np.pi * k)) / np.maximum(X_(t), 40)) ** 2)
    def sillons(t, q): a = np.abs(q); k = np.clip(a - 1, 0, 1); return -2.4 * np.exp(-np.abs(reins(t, k)) / 6.0) * lisse(a, 2.0, 1.90) - np.where(a <= 1, 2.8 * np.exp(-np.abs(t - t2) / 6.0) * (1 - .3 * np.minimum(a, 1) ** 6), 0)
    A = np.random.default_rng(31).random((13, 5)); B = np.random.default_rng(57).random((5, 6))
    def plis(t, q):
        """Reins : plis verticaux tires par la couture, plis couches en bas des bourrelets ; bourrelets : la couture en arc et des plis souples en biais dessous."""
        t, q = np.broadcast_arrays(np.asarray(t, float), np.asarray(q, float)); a = np.abs(q); k = np.clip(a - 1, 0, 1); x = np.where(a <= 1, a * s_c(t), s_c(t) + k * X_(t)); h = np.zeros(t.shape); bas = lisse(-reins(t, k), 1, 12)
        for i in range(13): x0 = 6 + 184 * (i + .5 + .55 * (A[i, 0] - .5)) / 13; l = 5.5 + 5 * A[i, 1]; d = x - x0 - .22 * (t1 - t) * (.3 + A[i, 2]); h = h + (.9 + 1.2 * A[i, 3]) * np.exp(-(d / l) ** 2) * bas * lisse(-reins(t, k), 62 + 34 * A[i, 4], 18)
        h = h - .5 * bas * lisse(-reins(t, k), 90, 18); m = a > 1; d = arc(t, k)
        for i in range(5): t_ = t1 + 26 + 46 * (i + .5 * B[i, 0]); p = .22 + .34 * B[i, 1]; xx = k * X_(t); e = (t - t_ - p * (xx - 20) - .0016 * (xx - 45) ** 2 * (B[i, 5] - .3)) / math.sqrt(1 + p * p); l = 7.5 + 5 * B[i, 2]; h = h + np.where(m, (.75 + .8 * B[i, 3]) * (np.exp(-(e / l) ** 2) - .55 * np.exp(-((e + 1.35 * l) / (.8 * l)) ** 2)) * lisse(xx, 2, 30) * lisse(xx, 96 + 10 * B[i, 4], 50) * lisse(d, 0, -14), 0)
        h = h + np.where(m, (np.where(d < 0, 1.5 * np.exp(-((d + 9) / 8) ** 2), .9 * np.exp(-((d - 9) / 8) ** 2)) - 2.8 * np.exp(-np.abs(d) / 4.5)) * lisse(a, 1.99, 1.90), 0); return h * lisse(a, 2.0, 1.94)
    s_c = pch(np.array([r(E0) for r in T]), S["c"]); fr, sil = fronces_coin(E0, E0.abscisse(1, 548), E0.abscisse(0, -30, 560), 77, 7, 1.3, 34.0)      # epaule : le bourrelet fronce la ou le ruban tourne
    def fronces(t, q): a = np.abs(q); return np.where((a > 1) & (a <= 2), fr(t, (2 - a) * X_(t) * 1.08), 0) * lisse(a, 2.0, 1.965)
    c = Coussin(E, T, S, I, corr, (4.2, 8.0, 24.0), -1, sillons, fronces, plis); c.t_reins, c.t_travers, c.arc, c.reins, c.dev, c.t_sillons = t1, t2, arc, reins, X_, sil; return c


def pose_dossier(P, incline=INCLINE):
    """Repere incline D (X, h, f) -> S."""
    P = np.asarray(P, float); a = np.radians(incline); c, s = np.cos(a), np.sin(a); return np.stack([P[..., 0] + PIVOT[0], PIVOT[1] + P[..., 1] * c + P[..., 2] * s, PIVOT[2] - P[..., 1] * s + P[..., 2] * c], -1)


# ------------------------------------------------------------------ coque arriere : deux pans et une arete centrale en pyramide qui monte dans l'appuie-tete
class Coque:
    def __init__(s, d):
        s.d = d; s.h0, s.h1 = -30.0, 580.0; s.W = lambda h: d.W(np.interp(h, d.E.q[:, 1], d.E.s)); s.bord = pch(d.I.q[::50, 1], d.I.q[::50, 0])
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
