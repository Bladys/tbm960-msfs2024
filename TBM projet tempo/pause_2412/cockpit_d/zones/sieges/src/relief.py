# -*- coding: utf-8 -*-
"""relief.py : la forme haute du cuir. Pour chaque panneau, relief(t, q, U, V) rend la hauteur (mm) au-dessus de la nappe lisse et ce qu'on y voit : coutures en creux, fil bleu, perforations, plis, bourrelets, grain.
Les memes fonctions servent a la maille haute (sommets) et a la cuisson des textures (pixels). Cotes lues sur 01d (guide 2025), aopa04 et 2206t : fil bleu a 11,5 mm du ruban, point de 5,8 mm tous les 8,5 mm, trous de 1,1 mm en quinconce tous les 4,85 mm."""
import math
import numpy as np
from noyau import *
import cuirs as C

lin = lambda c: (np.asarray(c, float) / 255) ** 2.2
BEIGE = np.array([224, 214, 200.]); BLEU = np.array([24, 78, 140.]); FIL = np.array([28, 62, 112.]); FIL_B = np.array([206, 192, 172.]); TROU = np.array([66, 55, 46.]); COUT = np.array([150, 134, 112.]); SANGLE = np.array([170, 163, 151.]); RAYURE = np.array([124, 117, 107.])


# ------------------------------------------------------------------ bruits en tuile (periodiques), tires une fois
class Tuile:
    """Image periodique n x n, un pixel = pas mm ; lecture bilineaire en mm."""

    def __init__(s, A, pas): s.A, s.pas, s.n = np.asarray(A, np.float32), pas, len(A)

    def __call__(s, U, V, ang=0.0, dec=(0.0, 0.0)):
        c, n = math.cos(ang), s.n; k = math.sin(ang); x = (np.asarray(U) * c - np.asarray(V) * k) / s.pas + dec[0]; y = (np.asarray(U) * k + np.asarray(V) * c) / s.pas + dec[1]; i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); a, b = (x - i).astype(np.float32), (y - j).astype(np.float32); i %= n; j %= n; i1, j1 = (i + 1) % n, (j + 1) % n; A = s.A; return A[j, i] * (1 - a) * (1 - b) + A[j, i1] * a * (1 - b) + A[j1, i] * (1 - a) * b + A[j1, i1] * a * b


def bande(n, lo, hi, graine, pente=0.0, etire=1.0):
    """Bruit periodique de longueurs d'onde lo a hi pixels, moyenne 0, ecart type 1."""
    g = np.random.default_rng(graine); f = np.fft.rfft2(g.standard_normal((n, n))); ky = np.fft.fftfreq(n)[:, None] * etire; kx = np.fft.rfftfreq(n)[None]; k = np.hypot(kx, ky); w = np.exp(-np.maximum(0, np.log2(np.maximum(k, 1e-9) * lo)) ** 2 * 4) * np.exp(-np.maximum(0, -np.log2(np.maximum(k, 1e-9) * hi)) ** 2 * 4) * np.where(k > 0, np.maximum(k, 1e-9) ** -pente, 0); a = np.fft.irfft2(f * w, (n, n)); return (a - a.mean()) / a.std()


def grain_cuir(n=512, cel=5.2, graine=3):
    """Grain de cuir : cellules irregulieres separees par de fins sillons. Hauteur 0 (sillon) a 1."""
    from scipy.spatial import cKDTree
    g = np.random.default_rng(graine); m = int(round(n / cel)); a, b = np.meshgrid(np.arange(m), np.arange(m)); P = np.stack([a.ravel() + .5 * (b.ravel() % 2), b.ravel()], 1) * n / m + g.normal(0, .30 * cel, (m * m, 2)); P %= n; Q = np.vstack([P + [i * n, j * n] for i in (-1, 0, 1) for j in (-1, 0, 1)]); Q = Q[(Q > -4 * cel).all(1) & (Q < n + 4 * cel).all(1)]; y, x = np.mgrid[:n, :n] + .5; d = bande(n, 14, 60, graine + 5); dx = bande(n, 14, 60, graine + 6); D = cKDTree(Q).query(np.stack([(x + 1.0 * d).ravel(), (y + 1.0 * dx).ravel()], 1), 2)[0]; e = (D[:, 1] - D[:, 0]).reshape(n, n) / cel; h = np.clip(e / .42, 0, 1); h = h * h * (3 - 2 * h); return .82 * h + .18 * (bande(n, 5, 14, graine + 9) * .25 + .5).clip(0, 1)


_c = {}


def bruit(nom):
    if nom not in _c:
        if nom == "grain": _c[nom] = Tuile(grain_cuir(), .26)
        elif nom == "grain2": _c[nom] = Tuile(grain_cuir(512, 6.6, 21), .26)
        elif nom == "mou": _c[nom] = Tuile(bande(512, 45, 160, 7), 1.0)
        elif nom == "plis": _c[nom] = Tuile(np.exp(-(np.abs(bande(512, 24, 120, 11, .4)) / .085) ** 1.4), .5)
        elif nom == "plis2": _c[nom] = Tuile(np.exp(-(np.abs(bande(512, 16, 70, 12, .4)) / .07) ** 1.4), .5)
        elif nom == "tache": _c[nom] = Tuile(bande(512, 20, 300, 13, .8), 1.0)
        elif nom == "fin": _c[nom] = Tuile(bande(512, 2.0, 6, 17), .26)
        elif nom == "daim": _c[nom] = Tuile(bande(512, 3, 30, 19, .5), .26)
    return _c[nom]


# ------------------------------------------------------------------ outils
class Champ:
    """Table d'une nappe : position et normale exactes, distances vraies en travers, sur une grille fine en (t, q)."""

    def __init__(s, p, dt=2.0, nq=120):
        s.p = p; t0, t1 = p.ts.min(), p.ts.max(); q0, q1 = p.qs.min(), p.qs.max(); t1 = t0 + 1.0 if p.nom == "tete_joue" else t1; s.t = np.linspace(t0, t1, max(8, int((t1 - t0) / dt) if t1 - t0 > 10 else 260)); s.q = np.linspace(q0, q1, nq); A, B = np.meshgrid(s.t, s.q, indexing="ij"); s.P = p.F(A, B); s.N = np.asarray(p.N(A, B)); s.d = np.zeros(A.shape); s.d[:, 1:] = np.cumsum(np.linalg.norm(np.diff(s.P, axis=1), axis=2), 1); s.dt = np.zeros(A.shape); s.dt[1:] = np.cumsum(np.linalg.norm(np.diff(s.P, axis=0), axis=2), 0)

    def lit(s, X, t, q):
        i = np.clip((np.asarray(t, float) - s.t[0]) / (s.t[-1] - s.t[0]) * (len(s.t) - 1), 0, len(s.t) - 1.0001); j = np.clip((np.asarray(q, float) - s.q[0]) / (s.q[-1] - s.q[0]) * (len(s.q) - 1), 0, len(s.q) - 1.0001); a, b = i.astype(int), j.astype(int); u_, v_ = i - a, j - b
        if X.ndim == 3: u_, v_ = u_[..., None], v_[..., None]
        return X[a, b] * (1 - u_) * (1 - v_) + X[a + 1, b] * u_ * (1 - v_) + X[a, b + 1] * (1 - u_) * v_ + X[a + 1, b + 1] * u_ * v_

    def bords(s, t, q):
        """Distances (mm) au premier et au dernier bord en travers."""
        d = s.lit(s.d, t, q); L = np.interp(np.asarray(t, float), s.t, s.d[:, -1]); return d, L - d


bosse = lambda d, l: np.exp(-(d / l) ** 2)
doux = lambda x, a, b: lisse(x, a, b)


def points(s, d, long=5.8, pas=8.5, larg=.55, dec=0.0, biais=.16):
    """Fil de couture : s le long, d en travers (mm). Rend (0..1 dans le fil, bombe du fil)."""
    x = (s + dec + d * biais) % pas - pas / 2; a = np.maximum(np.abs(x) - (long / 2 - larg), 0); r = np.hypot(a, d) / larg; return r, np.sqrt(np.clip(1 - r * r, 0, 1))


def plis_droits(x, y, L):
    """Plis : liste (x0, y0, x1, y1, largeur, hauteur) ; profil dissymetrique, s'efface aux deux bouts."""
    h = np.zeros(np.broadcast(x, y).shape)
    for x0, y0, x1, y1, w, a in L:
        dx, dy = x1 - x0, y1 - y0; l = math.hypot(dx, dy); s = ((x - x0) * dx + (y - y0) * dy) / l; d = ((x - x0) * -dy + (y - y0) * dx) / l; k = s / l; d = d + .06 * l * np.sin(3.1 * k) * (1 if a > 0 else -1); m = (k > -.02) & (k < 1.02)
        if not m.any(): continue
        e = np.sin(np.pi * np.clip(k, 0, 1)) ** .6 * (1 - .35 * np.clip(k, 0, 1)); h = h + np.where(m, abs(a) * e * (np.exp(-((d + .55 * w) / (w * .75)) ** 2) - 1.15 * np.exp(-(d / (w * .40)) ** 2) + .75 * np.exp(-((d - .75 * w) / (w * .95)) ** 2)), 0)
    return h


# ------------------------------------------------------------------ cuir
class Rendu:
    """Ce qu'un panneau montre : h (mm), alb (lineaire), rug, et creux (0..1) pour l'occlusion fine."""

    def __init__(s, n): s.h = np.zeros(n); s.alb = np.empty(n + (3,)); s.rug = np.full(n, .5); s.occ = np.ones(n); s.met = np.zeros(n)

    def teinte(s, m, c, rug=None):
        m = np.clip(m, 0, 1); s.alb = s.alb * (1 - m[..., None]) + lin(c) * m[..., None]
        if rug is not None: s.rug = s.rug * (1 - m) + rug * m


def cuir_nu(r, U, V, g, pxmm, amp=1.0, use=0.0):
    """Fond de cuir : grain, mollesse de la mousse, veines, nuances ; use : 0 a 1, poli par l'usage."""
    G = bruit("grain")(U, V, .3 * g, (g * 37.7, g * 91.3)); G2 = bruit("grain2")(U, V, 1.1 + .4 * g, (g * 53.1, g * 17.9)); m = doux(bruit("tache")(U, V, .7 * g, (g * 11, g * 7)), -.6, .6); G = G * (1 - m) + G2 * m; mou = bruit("mou")(U, V, .5 * g, (g * 71, g * 29)); v = bruit("plis")(U, V, g, (g * 19, g * 43)) * doux(bruit("tache")(U, V, g + 1, (g * 5, 3)), .1, 1.2); v2 = bruit("plis2")(U, V, g + .8, (g * 23, g * 13)) * doux(bruit("tache")(U, V, g + 2, (3, g * 5)), .3, 1.4); ta = bruit("tache")(U, V, 2 + g, (g * 3, g * 9))
    r.h = r.h + amp * (.060 * G * (1 - .45 * use) + .38 * mou - .09 * v - .06 * v2); r.alb[:] = lin(BEIGE); r.alb *= (1 + .022 * ta - .030 * (1 - G) - .035 * v - .02 * v2)[..., None]; r.alb *= np.array([1.0, 1 - .004, 1 - .010]) ** np.clip(ta, -2, 2)[..., None]; r.rug = .47 + .05 * (1 - G) + .02 * ta - .07 * use * (.7 + .3 * G); r.occ = r.occ * (1 - .10 * (1 - G)); return G


def couture(r, d, larg=1.5, prof=1.5, arrondi=4.0, bomb=.7, sale=.55):
    """Couture simple : deux bords replies qui se touchent ; d = distance signee ou non (mm)."""
    a = np.abs(d); r.h = r.h - prof * np.exp(-(a / (larg * .55)) ** 1.6) - bomb * np.exp(-(a / arrondi) ** 2); r.teinte(.85 * np.exp(-(a / (larg * .50)) ** 2), COUT); r.alb *= (1 - .10 * sale * np.exp(-(a / 5.0)))[..., None]; r.occ = r.occ * (1 - .62 * np.exp(-(a / (larg * .62)) ** 2)); r.rug = r.rug + .10 * np.exp(-(a / 1.4) ** 2)


def surpiqure(r, d, s, pxmm, coul=FIL, long=5.8, pas=8.5, larg=.55, dec=0.0, sillon=.55, froisse=.22):
    """Ligne de points en creux, avec les petites fronces que le fil tire dans le cuir."""
    k, b = points(s, d, long, pas, larg, dec); x = (s + dec) % pas - pas / 2; fr = np.cos(2 * np.pi * x / pas); r.h = r.h - sillon * np.exp(-(d / 1.25) ** 2) + froisse * fr * np.exp(-(np.abs(d) / 4.2)) * np.exp(-(d / 9) ** 2); trou = np.exp(-((np.abs(x) - long / 2) / .55) ** 2 - (d / .55) ** 2); r.h = r.h - .45 * trou
    m = np.clip((1 - k) * larg * pxmm + .5, 0, 1); r.h = np.where(k < 1, np.maximum(r.h, r.h + .62 * b), r.h); tors = .5 + .5 * np.sin(2 * np.pi * (s * 1.25 + d * 1.6)); r.teinte(m, coul, .62); r.alb *= (1 - .28 * m * tors)[..., None]; r.alb *= (1 - .30 * trou * (1 - m))[..., None]; r.occ = r.occ * (1 - .30 * np.exp(-(d / 1.0) ** 2) * (1 - m))


def perfore(r, x, y, marge, pxmm, pas=4.85, d=1.10):
    """Trous en quinconce : x en travers (0 a l'axe, symetrique), y le long. marge : 0..1, pas de trou a 0."""
    b = pas * math.sqrt(3) / 2; j = np.round(y / b); best = np.full(np.shape(x), 9e9); dec = np.zeros(np.shape(x))
    for k in (-1, 0, 1):
        jj = j + k; o = np.where(jj % 2 == 0, 0, pas / 2); i = np.round((x - o) / pas); cx, cy = i * pas + o, jj * b; best = np.minimum(best, np.hypot(x - cx, y - cy))
    m = np.clip((d / 2 - best) * pxmm + .5, 0, 1) * marge; r.h = r.h - .42 * lisse(best, d * .85, d * .30) * marge - .10 * np.exp(-(best / 1.5) ** 2) * marge; r.teinte(m * .92, TROU, .85); r.occ = r.occ * (1 - .55 * m)


def bourrelet_couture(r, e, s, pxmm, dec=0.0, off=11.5):
    """Le jonc de cuir entre le ruban et la ligne de points : bombe, puis la surpiqure ; e = distance au ruban."""
    x = np.clip(e / off, 0, 1.0); r.h = r.h + np.where(e < off, 1.15 * (1 - (2 * x - 1) ** 2) ** .8, 0) - .5 * np.exp(-(e / .9) ** 2); surpiqure(r, e - off, s, pxmm, dec=dec); r.occ = r.occ * (1 - .35 * np.exp(-(e / .8) ** 2))


G0 = np.random.default_rng(960)


def _alea(n, g): return np.random.default_rng(g).random((n, 6))


def assise_centre(ch, t, q, U, V, pxmm):
    c = ch.p.info["c"]; tc = ch.p.info["couture"][0]; r = Rendu(np.shape(t)); x, e = ch.bords(t, q); dt = t - tc; cuir_nu(r, U, V, 1.0, pxmm, use=.8 * lisse(t, 40, 110) * lisse(t, 420, 330)); perfore(r, x, dt + 2.0, doux(e, .9, 1.5) * doux(np.abs(dt), 3.2, 4.0), pxmm); couture(r, e, 1.3, 1.3); couture(r, dt, 1.6, 1.6, 5.0, .9); r.h = r.h - .35 * np.exp(-np.abs(e) / 6) * np.cos(2 * np.pi * t / 23 + 2 * np.sin(t / 31)); return r


def assise_bourrelet(ch, t, q, U, V, pxmm):
    r = Rendu(np.shape(t)); x, e = ch.bords(t, q); cuir_nu(r, U, V, 2.0, pxmm, use=.6 * lisse(t, 40, 110) * lisse(t, 420, 330) * lisse(x, 90, 50)); couture(r, x, 1.3, 1.3); bourrelet_couture(r, e, t, pxmm); c = ch.p.info["c"]; E = c.E; tz = lambda z: float(E.abscisse(0, z)); t0, t1 = tz(296), float(E.abscisse(1, -262.0, 400)); A = _alea(17, 5); L = []
    for i in range(17): tt = t0 + (t1 - t0) * (i + .5 + .35 * (A[i, 0] - .5)) / 17; k = math.sin(math.pi * (i + .5) / 17) ** .7; L.append((tt, 13.0, tt + (A[i, 1] - .5) * 14, 13 + (22 + 46 * A[i, 2]) * k, 4.2 + 3.2 * A[i, 3], (.55 + .75 * A[i, 4]) * k + .12))
    B = _alea(9, 6)
    for i in range(9): tt = 60 + (t0 - 60) * (i + .5) / 9; L.append((tt, 13, tt + 8 * (B[i, 1] - .5), 13 + 10 + 16 * B[i, 2], 3.6, .14 + .16 * B[i, 3]))
    r.h = r.h + plis_droits(t, e, L); f = np.exp(-(x / 13)) * np.cos(2 * np.pi * t / 19 + 1.6 * np.sin(t / 27)); r.h = r.h - .28 * f; return r


def ruban(ch, t, q, U, V, pxmm):
    """Bande de daim bleu en creux entre deux bords de cuir roules."""
    r = Rendu(np.shape(t)); x, e = ch.bords(t, q); L = x + e; k = x / np.maximum(L, 1e-6); d = np.minimum(k, 1 - k) * 11.0; cuir_nu(r, U, V, 3.0, pxmm, .6); D = bruit("daim")(U, V, .2); bleu = np.clip((d - 1.15) * pxmm + .5, 0, 1); r.teinte(bleu, BLEU, .90); r.alb *= (1 + bleu * (.11 * D * .5 + .05 * bruit("tache")(U * 3, V * 3)))[..., None]; r.alb *= (1 - .42 * bleu * np.exp(-(d - 1.15).clip(0) / .8))[..., None]; r.h = r.h * (1 - .5 * bleu) + bleu * .05 * D; r.occ = r.occ * (1 - .50 * bleu * np.exp(-(d - 1.15).clip(0) / .9)); return r


def flanc(ch, t, q, U, V, pxmm):
    c = ch.p.info["c"]; r = Rendu(np.shape(t)); x, e = ch.bords(t, q); cuir_nu(r, U, V, 4.0, pxmm, 1.0); bourrelet_couture(r, x, t, pxmm, dec=3.1); A = _alea(12, 8); L = []
    if ch.p.nom.startswith("assise"):
        E = c.E; t0, t1 = float(E.abscisse(0, 270.0)), float(E.abscisse(1, -240.0, 400))
        for i in range(12): tt = t0 + (t1 - t0) * (i + .5 + .5 * (A[i, 0] - .5)) / 12; k = math.sin(math.pi * (i + .5) / 12) ** .6; L.append((tt, 14, tt + (A[i, 1] - .5) * 22, 14 + (20 + 38 * A[i, 2]) * k, 5.0 + 4 * A[i, 3], (.35 + .55 * A[i, 4]) * k + .1))
        for i in range(8): tt = 70 + (t0 - 40) * (i + .5) / 8; L.append((tt, 92, tt + 30 * (A[i, 1] - .5), 60 - 14 * A[i, 2], 7, .25 + .3 * A[i, 3]))
    else:
        for i in range(12): tt = 40 + 520 * (i + .3 + .4 * A[i, 0]) / 12; L.append((tt, 14, tt + 12 * (A[i, 1] - .5), 26 + 14 * A[i, 2], 4.5, .12 + .16 * A[i, 3]))
    r.h = r.h + plis_droits(t, x, L); return r


def dossier_centre(ch, t, q, U, V, pxmm):
    c = ch.p.info["c"]; t1, t2 = ch.p.info["couture"]; r = Rendu(np.shape(t)); x, e = ch.bords(t, q); a, b = t - t1, t - t2; cuir_nu(r, U, V, 5.0, pxmm, use=.7 * lisse(t, 110, 180) * lisse(t, 540, 460)); perfore(r, x, a + 2.0, doux(e, .9, 1.5) * doux(a, 3.4, 4.2) * doux(np.abs(b), 3.2, 4.0) * lisse(t, c.L - 30, c.L - 34), pxmm); couture(r, e, 1.3, 1.3); couture(r, a, 1.6, 1.7, 5.0, .9); couture(r, b, 1.6, 1.6, 5.0, .9); A = _alea(9, 11); L = []
    for i in range(9): xx = 4 + 80 * (i + .5 + .5 * (A[i, 0] - .5)) / 9; L.append((t1 - 3, xx, t1 - 26 - 52 * A[i, 1], xx + 10 * (A[i, 2] - .5), 4.0 + 2.4 * A[i, 3], .30 + .50 * A[i, 4]))
    r.h = r.h + plis_droits(t, x, L); return r


def couture_arc(ch, t, q):
    """Couture en arc qui traverse le bourrelet du dossier, du plus large du panneau central au ruban (photo aopa04). Rend la distance signee (mm)."""
    x, e = ch.bords(t, q); k = x / np.maximum(x + e, 1e-6); tm = float(ch.p.info["c"].E.abscisse(1, 372.0)); return (t - (tm + 62 * k - 34 * np.sin(np.pi * k) * (1 - .3 * k))) / np.sqrt(1 + ((62 - 34 * np.pi * np.cos(np.pi * k)) / np.maximum(x + e, 40)) ** 2)


def dossier_bourrelet(ch, t, q, U, V, pxmm):
    c = ch.p.info["c"]; t1, t2 = ch.p.info["couture"]; r = Rendu(np.shape(t)); x, e = ch.bords(t, q); cuir_nu(r, U, V, 6.0, pxmm, use=.35 * lisse(t, 110, 180) * lisse(x, 80, 40)); couture(r, x, 1.3, 1.3); m = doux(e, 10.5, 12.5); s = couture_arc(ch, t, q); k = x / np.maximum(x + e, 1e-6); s2 = t - (t1 - 10 * np.sin(np.pi * np.clip(k, 0, 1)))
    for d, p in ((s, 1.3), (s2, 1.4)):
        a = Rendu(np.shape(t)); a.alb[:] = r.alb; a.rug = r.rug.copy(); a.occ = r.occ.copy(); a.h = r.h.copy(); couture(a, d, 1.4, p, 4.6, .8); g = m[..., None]; r.alb = r.alb * (1 - g) + a.alb * g; r.h = r.h * (1 - m) + a.h * m; r.occ = r.occ * (1 - m) + a.occ * m; r.rug = r.rug * (1 - m) + a.rug * m
    bourrelet_couture(r, e, t, pxmm, dec=1.7); ap = float(c.E.abscisse(1, 586.0, 40)); r.h = r.h - .55 * np.exp(-((t - ap) / 1.1) ** 2) * (e < 11.5); r.alb *= (1 - .18 * np.exp(-((t - ap) / .9) ** 2) * (e < 11.5))[..., None]; A = _alea(26, 12); L = []
    for i in range(11): tt = 128 + 220 * (i + .5 + .4 * (A[i, 0] - .5)) / 11; w = math.exp(-((tt - 178) / 90) ** 2); L.append((tt, 3, tt - 14 + 22 * (A[i, 1] - .5), 22 + 46 * A[i, 2], 4.5 + 3 * A[i, 3], (.25 + .55 * A[i, 4]) * w + .06))
    for i in range(11, 19): xx = 8 + 92 * (i - 11 + .5) / 8; L.append((t1 - 4, xx, t1 - 28 - 48 * A[i, 1], xx + 12 * (A[i, 2] - .5), 4.4 + 2.4 * A[i, 3], .30 + .5 * A[i, 4]))
    for i in range(19, 26): tt = 470 + 120 * (i - 19 + .5) / 7; L.append((tt, 100 - 13, tt + 8 * (A[i, 1] - .5), 100 - 13 - 16 - 18 * A[i, 2], 4.0, .16 + .2 * A[i, 3]))
    r.h = r.h + plis_droits(t, x, L); return r


def coque(ch, t, q, U, V, pxmm):
    """Dos du dossier autour du corps rigide : panneau rentre borde d'une rainure."""
    r = Rendu(np.shape(t)); cuir_nu(r, U, V, 7.0, pxmm, .7); x = np.abs(q); w = ch.lit(ch.P, t, q); W = np.abs(ch.lit(ch.P, t, np.full(np.shape(t), ch.q[-1])))[..., 0] / max(abs(ch.q[-1]), 1e-6); d = W * (1 - x); h = w[..., 1]; g = np.minimum(d - 17.0, 566 - h); a = doux(g, -.8, .8); r.h = r.h - .9 * a - 1.0 * np.exp(-(g / 1.2) ** 2); r.occ = r.occ * (1 - .4 * np.exp(-(g / 1.2) ** 2)); r.alb *= (1 - .16 * np.exp(-(g / 1.1) ** 2))[..., None]; r.rug = r.rug + .04; return r


def tete_bande(ch, t, q, U, V, pxmm):
    r = Rendu(np.shape(t)); P = ch.lit(ch.P, t, q); d = (1 - np.abs(q)) * 86.0; s = np.asarray(t) * 760.0; av = lisse(np.asarray(t) % 1.0, .30, .20); cuir_nu(r, U, V, 8.0, pxmm, use=.5 * av * lisse(np.abs(q), .8, .4)); couture(r, d, 1.3, 1.4); surpiqure(r, d - 5.0, s, pxmm, FIL_B, 3.6, 5.2, .36, sillon=.40, froisse=.16); return r


def tete_joue(ch, t, q, U, V, pxmm):
    r = Rendu(np.shape(t)); d = ch.info_d(t, q); s = np.asarray(t) * 760.0; cuir_nu(r, U, V, 9.0, pxmm, 1.0); couture(r, d, 1.3, 1.4); surpiqure(r, d - 5.0, s, pxmm, FIL_B, 3.6, 5.2, .36, dec=1.1, sillon=.40, froisse=.16); return r


def uni(ch, t, q, U, V, pxmm):
    r = Rendu(np.shape(t)); cuir_nu(r, U, V, 10.0, pxmm, .8); return r


def bras_bande(ch, t, q, U, V, pxmm):
    r = Rendu(np.shape(t)); d = (1 - np.abs(q)) * 21.0; cuir_nu(r, U, V, 11.0, pxmm, .9, use=.6); couture(r, d, 1.2, 1.2, 3.0, .5); surpiqure(r, d - 4.2, np.asarray(t), pxmm, FIL_B, 3.6, 5.2, .34, sillon=.35, froisse=.12); return r


def bras_joue(ch, t, q, U, V, pxmm):
    r = Rendu(np.shape(t)); d = ch.info_d(t, q); cuir_nu(r, U, V, 12.0, pxmm, .9); couture(r, d, 1.2, 1.2, 3.0, .5); return r


def sangle(ch, t, q, U, V, pxmm):
    """Sangle tissee : armure en chevrons, trois rayures, lisieres, ourlets piques au bout."""
    S = ch.p.info["s"]; r = Rendu(np.shape(t)); x = np.asarray(q) * S.larg / 2; s = S.L - np.asarray(t); p = 1.55; ch_ = np.abs(((x / 5.2) % 2) - 1) * 5.2; tr = .5 + .5 * np.cos(2 * np.pi * (s + .55 * ch_) / p); fil = .5 + .5 * np.cos(2 * np.pi * x / .92); w = tr * .75 + .25 * fil; f = bruit("fin")(U, V); r.alb[:] = lin(SANGLE); ray = sum(np.clip((2.9 - np.abs(x - c)) * pxmm + .5, 0, 1) for c in (-11.5, 0, 11.5)); r.teinte(ray, RAYURE); r.alb *= (.70 + .34 * w + .03 * f)[..., None]; r.h = .13 * w; lis = np.clip((np.abs(x) - (S.larg / 2 - 1.5)) * pxmm + .5, 0, 1); r.h = r.h - .10 * lis; r.alb *= (1 - .10 * lis)[..., None]; r.rug = .74 + .06 * (1 - w); r.occ = 1 - .22 * (1 - w); cou = np.zeros(np.shape(t)); r.h = r.h + .5 * doux(s, 46, 45.2) * (1 - doux(s, 46.8, 46)) * 0
    zones = [(9.0, 34.0)] + ([(S.L - S.c.abscisse(1, -137 + 150 * .98) + 45, S.L - S.c.abscisse(1, -137 + 150 * .98) + 71)] if "harnais" in S.nom else [])
    for i, (a, b) in enumerate(zones):
        m = doux(s, a - .4, a + .4) * doux(s, b + .4, b - .4); r.h = r.h + .55 * m; r.teinte(m * (.55 if i else .0), RAYURE * .72); y = (s - a) / (b - a); dent = np.minimum.reduce([np.abs(x - 20.5 * np.sin(2 * np.pi * (y * k + f0) / 1.0)) / math.sqrt(1 + (20.5 * 2 * np.pi * k / (b - a)) ** 2 * .35) for k, f0 in ((2.0, 0), (2.0, .5))] + [np.abs(s - a - 2.2), np.abs(s - b + 2.2)]); z = np.exp(-(dent / .48) ** 2) * m * (np.abs(x) < 21.5) * (.6 + .4 * np.cos(2 * np.pi * (x + s) / 2.6)); r.h = r.h + .22 * z; r.teinte(z * .75, (92, 86, 78) if not i else (60, 57, 52))
    return r


def cache(ch, t, q, U, V, pxmm):
    r = Rendu(np.shape(t)); r.alb[:] = lin((52, 49, 46)); r.rug[:] = .85; return r


def _bord_joue(ch):
    """Distance vraie au bord de la joue d'appuie-tete (a = pi/2) ou d'accoudoir (w = 0 ou 1)."""
    if ch.p.nom == "tete_joue": d = ch.d[:, -1:] - ch.d; return lambda t, q: ch.lit(d, np.asarray(t), q)
    L = ch.d[:, -1:]; d = np.minimum(ch.d, L - ch.d); return lambda t, q: ch.lit(d, t, q)


FN = dict(assise_centre=assise_centre, assise_centre_bec=assise_centre, assise_bourrelet=assise_bourrelet, assise_bourrelet_bec=assise_bourrelet, assise_ruban=ruban, assise_ruban_bec=ruban, assise_flanc=flanc, assise_flanc_bec=flanc, dossier_centre=dossier_centre, dossier_bourrelet=dossier_bourrelet, dossier_ruban=ruban, dossier_flanc=flanc, dossier_coque=coque, dossier_coque_bord=coque, tete_bande=tete_bande, tete_joue=tete_joue, tete_entaille=uni, assise_bavette=uni, bras_bande=bras_bande, bras_joue=bras_joue)


def fonction(p):
    if p.genre == "sangle": return sangle
    if p.genre in ("cache",): return cache
    return FN.get(p.nom, uni)


def champ(p):
    c = Champ(p, dt=2.0, nq=160 if p.genre in ("bourrelet", "flanc", "centre") else 90)
    if p.nom in ("tete_joue", "bras_joue"): c.info_d = _bord_joue(c)
    return c
