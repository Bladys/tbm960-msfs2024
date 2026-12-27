# -*- coding: utf-8 -*-
"""relief.py : la forme haute du cuir. Pour chaque panneau, relief(t, q, U, V) rend la hauteur (mm) au-dessus de la nappe lisse et ce qu'on y voit : coutures en creux, fil bleu, perforations, plis, bourrelets, grain.
Les memes fonctions servent a la maille haute (sommets) et a la cuisson des textures (pixels). Cotes lues sur 01d (guide 2025), aopa04 et 2206t : fil bleu a 11,5 mm du ruban, point de 5,8 mm tous les 8,5 mm, trous de 1,1 mm en quinconce tous les 4,85 mm."""
import math
import numpy as np
from noyau import *
import cuirs as C

lin = lambda c: (np.asarray(c, float) / 255) ** 2.2
BEIGE = np.array([205, 193, 173.])                        # LIGHT SAND, comme les sieges passagers : la couleur du cuir se change ici
BLEU = np.array([56, 93, 137.]); FIL = np.array([93, 125, 163.])      # ruban et fil de la bande commune (refonte/commun/bandes.py, lisere)
FIL_B = np.array([112, 116, 124.]); TROU = np.array([58, 50, 43.]); COUT = np.array([120, 104, 84.]); SANGLE = np.array([38, 38, 41.]); RAYURE = np.array([27, 27, 29.])      # sangles noires, trois raies a peine plus sombres (photo 10a)
RUB = 2.3                                                 # demi-largeur du ruban, mm
T_ = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/travail/"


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
        elif nom in ("cuir", "sillon"): G = np.load(T_ + "grain.npz"); _c["cuir"], _c["sillon"] = Tuile(G["h"], 1 / 6.0), Tuile(G["S"], 1 / 6.0)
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

    def __init__(s, p, dt=.7, nq=240):
        s.p = p; t0, t1 = p.ts.min(), p.ts.max(); q0, q1 = p.qs.min(), p.qs.max(); t1 = t0 + 1.0 if p.nom == "tete_joue" else t1; s.t = np.linspace(t0, t1, max(8, int((t1 - t0) / dt) if t1 - t0 > 10 else 260)); s.q = np.linspace(q0, q1, nq); A, B = np.meshgrid(s.t, s.q, indexing="ij"); s.P = (getattr(p, "Fp", None) or p.F)(A, B); s.N = np.asarray(p.Np(A, B));  s.d = np.zeros(A.shape); s.d[:, 1:] = np.cumsum(np.linalg.norm(np.diff(s.P, axis=1), axis=2), 1); s.dt = np.zeros(A.shape); s.dt[1:] = np.cumsum(np.linalg.norm(np.diff(s.P, axis=0), axis=2), 0)

    def lit(s, X, t, q):
        i = np.clip((np.asarray(t, float) - s.t[0]) / (s.t[-1] - s.t[0]) * (len(s.t) - 1), 0, len(s.t) - 1.0001); j = np.clip((np.asarray(q, float) - s.q[0]) / (s.q[-1] - s.q[0]) * (len(s.q) - 1), 0, len(s.q) - 1.0001); a, b = i.astype(int), j.astype(int); u_, v_ = i - a, j - b
        if X.ndim == 3: u_, v_ = u_[..., None], v_[..., None]
        return X[a, b] * (1 - u_) * (1 - v_) + X[a + 1, b] * u_ * (1 - v_) + X[a, b + 1] * (1 - u_) * v_ + X[a + 1, b + 1] * u_ * v_

    def long(s, t, q0):
        """Longueur vraie (mm) le long de la ligne q = q0 : les points de couture gardent leur pas dans les virages."""
        return np.interp(np.asarray(t, float), s.t, s.dt[:, int(np.argmin(np.abs(s.q - q0)))])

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


class Bruit:
    """Bruit lisse periodique (B-spline cubique), centre, ecart type 1 ; coordonnees en mailles."""

    def __init__(s, dim, graine): n = {1: 8192, 2: 512}[dim]; s.f = np.random.default_rng(graine).standard_normal((n,) * dim).astype(np.float32); s.k = 1.0; z = np.random.default_rng(1).random((dim, 20000)) * n; s.k = 1 / float(s(*z).std())

    def __call__(s, *x): from scipy import ndimage as ND; x = np.broadcast_arrays(*x); return s.k * ND.map_coordinates(s.f, np.stack([np.ravel(v) for v in x]), order=3, mode="grid-wrap", prefilter=False).reshape(np.shape(x[0]))


B1, B2 = Bruit(1, 5), Bruit(2, 6)
GAIN = 1.20                                               # la carte a 4 px/mm adoucit les sillons de 0,6 mm : on rend au grain sa pente


def cuir_nu(r, U, V, g, pxmm, amp=1.0, use=0.0, grain=1.0, vieux=1.0):
    """Cuir commun : grain, rides obliques et fines, mollesse de la mousse, nuances ; use : 0 a 1, poli par l'usage ; grain : part du grain (0,45 sur le cuir perfore)."""
    a = .37 * g; dec = (g * 377.7, g * 913.3); G, S = bruit("cuir")(U, V, a, dec), bruit("sillon")(U, V, a, dec); k = grain * (1 - .25 * use); h = GAIN * k * G + .13 * B2(U / 34 + g * 7, V / 34 + 3) + .22 * amp * B2(U / 78 + 40 + g * 3, V / 66 + g)
    m = lisse(B2(U / 52 + 5 + g, V / 40 + 3), -.7, .9) * vieux
    for an, l, z in ((.42, 5.2, .11), (-.62, 6.8, .10), (.10, 11.0, .12)): c, s_ = math.cos(an + a), math.sin(an + a); w = .8 * B2(U / 30 + 9 * an, V / 30 + g); v = B2((-U * s_ + V * c) / l + w, (U * c + V * s_) / (6.5 * l) + 31 * an + g); h = h + z * m * (1.0 - 1.25 * np.sqrt(v * v + .015))
    r.h = r.h + h; cl, nu = np.clip(B2(U / 31 + 27 + g, V / 31), -2.2, 2.2), np.clip(.6 * B2(U / 23 + 11, V / 23 + g) + .4 * B2(U / 8 + 3, V / 8 + g), -2.2, 2.2); r.alb[:] = lin(BEIGE); r.alb *= ((1 + .016 * cl + .010 * nu) * (1 - .10 * k * S))[..., None]; r.alb *= np.stack([1 + .004 * cl, 1 + 0 * cl, 1 - .006 * cl], -1); r.rug = .455 + .032 * nu + .07 * k * S - .055 * use * (1 - S); r.occ = r.occ * (1 - .22 * k * S); return S


COUTURE = dict(ruban=(0, .9, .36, 9.5, 19.0, 0.0), point=(0, .9, .20, 8.0, 10.0, 0.0), joint=(.30, .8, .42, 13.0, 26.0, 0.0))


def tension(r, d, s, genre, g, cote=1):
    """Plis de tension en travers d'une couture, irreguliers, qui meurent sur le panneau (meme dessin que les sieges passagers)."""
    p, w, amp, pas, portee, d0 = COUTURE[genre]; d = np.maximum(d, 0); h = -p * np.exp(-(d / w) ** 2); g = g * 37.7 + (cote > 0) * 11.3; k = .75 + .55 * np.clip(B1(s / 34.0 + g), -1.3, 1.6); R = portee * (1 + .30 * B1(s / 21.0 + g + 400)); y = s + .30 * d * B1(s / 46.0 + g + 900); v = B2(2 * y / pas, d / (1.5 * portee) + g); v2 = B2(2 * y / (2.3 * pas) + 70, d / (3.0 * portee) + g + 9)
    f = (np.sqrt(v * v + .05) - .75) * .75 + .25 * v; f2 = np.sqrt(v2 * v2 + .05) - .75; m = 1 - np.exp(-(d / 1.6) ** 2); r.h = r.h + h + amp * np.clip(k, 0, 1.7) * m * (f * np.exp(-(d / R) ** 1.4) + .8 * f2 * np.exp(-(d / (1.9 * R)) ** 1.6))


def couture(r, d, larg=1.5, prof=1.0, arrondi=3.0, bomb=.35, sale=.5):
    """Couture simple : deux bords replies qui se touchent. Le grand pli est deja dans la nappe ; ici, le trait et son ombre."""
    a = np.abs(d); r.h = r.h - prof * np.exp(-(a / (larg * .55)) ** 1.6) - bomb * np.exp(-(a / arrondi) ** 2); r.teinte(.80 * np.exp(-(a / (larg * .50)) ** 2), COUT); r.alb *= (1 - .16 * sale * np.exp(-(a / 4.0)))[..., None]; r.occ = r.occ * (1 - .72 * np.exp(-(a / (larg * .75)) ** 2)) * (1 - .22 * np.exp(-(a / 4.5))); r.rug = r.rug + .10 * np.exp(-(a / 1.4) ** 2)


def fil(r, s, y, pxmm, coul=FIL, g=1, pas=4.2, long_=3.1, diam=.78, incl=.10):
    """Rang de points sellier : fil epais, chaque point plonge dans son trou. s le long, y en travers (mm)."""
    q = s / pas + .37 * g; i = np.floor(q); dx = (q - i - .5) * pas; m = i.astype(np.int64) - int(i.min()) if i.size else i.astype(np.int64); D = np.random.default_rng(int(97 * g) + 5).random((int(m.max()) + 1 if m.size else 1, 4)) - .5; d = D[m]; x = dx + .16 * d[..., 0]; w = y - incl * x - .10 * d[..., 1]; t = np.clip(np.abs(x) / (long_ / 2 * (1 + .10 * d[..., 2])), 0, 1.4); R = diam / 2 * np.sqrt(np.clip(1 - np.clip(t, 0, 1) ** 7, .04, 1)) * (1 + .10 * np.exp(-(t / .45) ** 2)); rond = np.sqrt(np.clip(1 - (w / np.maximum(R, 1e-6)) ** 2, 0, 1)); dans = np.clip((R - np.abs(w)) * pxmm + .5, 0, 1) * np.clip((1 - t) * long_ / 2 * pxmm + .5, 0, 1); arc = .40 * np.sqrt(np.clip(1 - np.clip(t, 0, 1) ** 3, 0, 1)); brin = np.sin(2 * np.pi * (x + .85 * w) / .78)
    trou = np.exp(-(((np.abs(dx) - pas / 2) / .50) ** 2 + (y / .40) ** 2) ** 1.4); sil = np.exp(-(y / 1.25) ** 2); r.h = r.h - (.20 * trou + .22 * sil) * (1 - dans) + dans * (arc * rond + .03 * brin * rond); omb = np.clip(.40 * np.exp(-(np.maximum(np.abs(w) - R, 0) / .34) ** 2) * (t < 1.12) + .80 * trou, 0, .88) * (1 - dans); r.alb *= (1 - omb)[..., None]; r.teinte(dans, coul, .62); r.alb *= (1 - dans * (1 - (1 + .10 * d[..., 3]) * (.78 + .26 * rond) * (.92 + .08 * brin)))[..., None]; r.occ = r.occ * (1 - .5 * omb) * (1 - .25 * dans * (1 - rond))


def surpiqure(r, d, s, pxmm, coul=FIL_B, long=3.1, pas=4.2, larg=.39, dec=0.0, sillon=.35, froisse=.12):
    """Rang de points isole (appuie-tete, accoudoir, dos)."""
    r.h = r.h - sillon * np.exp(-(d / 1.4) ** 2); fil(r, s + dec, d, pxmm, coul, 1 + dec, pas, long, 2 * larg); tension(r, np.abs(d), s, "point", 3 + dec, np.sign(d))


def perfore(r, x, y, marge, pxmm, pas=5.0, d=1.0):
    """Trous en quinconce (5 x 8,53 mm, 1 mm, bords rentres) : x en travers (0 a l'axe), y le long. marge : 0..1, pas de trou a 0."""
    b = 8.53 / 2; j = np.round(y / b); best = np.full(np.shape(x), 9e9)
    for k in (-1, 0, 1): jj = j + k; o = np.where(jj % 2 == 0, 0, pas / 2); i = np.round((x - o) / pas); best = np.minimum(best, np.hypot(x - i * pas - o, y - jj * b))
    m = np.clip((d / 2 + .04 - best) * pxmm + .5, 0, 1) * marge; r.h = r.h - marge * (.10 * (1 - lisse(best, .5, 1.25)) + .50 * (1 - lisse(best, .30, .68))); r.teinte(m * .94, TROU, .85); r.occ = r.occ * (1 - .65 * m) * (1 - .15 * marge * (1 - lisse(best, .5, 1.1)))


G0 = np.random.default_rng(960)


def _alea(n, g): return np.random.default_rng(g).random((n, 6))


def assise_centre(ch, t, q, U, V, pxmm):
    c = ch.p.info["c"]; r = Rendu(np.shape(t)); x, e = ch.bords(t, q); s = ch.long(t, 0.0); dt = s - ch.long(c.t_couture, 0.0); cuir_nu(r, U, V, 1.0, pxmm, use=.8 * lisse(t, 40, 110) * lisse(t, 420, 330), grain=.55); perfore(r, x, dt + 2.13, doux(e, 3.2, 3.8) * doux(np.abs(dt), 4.0, 4.6), pxmm); couture(r, e, 1.3, .8); couture(r, dt, 1.6, 1.0); tension(r, e, s, "joint", 1); tension(r, np.abs(dt), x, "joint", 2, np.sign(dt)); return r


def assise_bourrelet(ch, t, q, U, V, pxmm):
    r = Rendu(np.shape(t)); x, e = ch.bords(t, q); s = ch.long(t, 1.5); cuir_nu(r, U, V, 2.0, pxmm, use=.6 * lisse(t, 40, 110) * lisse(t, 420, 330) * lisse(x, 90, 50)); couture(r, x, 1.3, .8); tension(r, x, s, "joint", 4); tension(r, e + RANG, ch.long(t, 2.0), "ruban", 5); return r


def ruban(ch, t, q, U, V, pxmm):
    """Bande cousue : le ruban de daim bombe et rentre entre deux joncs de cuir, un rang de points sellier de chaque cote."""
    r = Rendu(np.shape(t)); x, e = ch.bords(t, q); y = x / np.maximum(x + e, 1e-6) * C.BANDE - C.BANDE / 2; cuir_nu(r, U, V, 3.0, pxmm, .3, grain=.7, vieux=.4); a = np.abs(y); sm = ch.long(t, 2.5); g = 1.0 if ch.p.nom.startswith("assise") else 5.0
    for i, (y0, q0) in enumerate(((-C.BANDE / 2 + C.RANG, 2 + C.RANG / C.BANDE), (C.BANDE / 2 - C.RANG, 3 - C.RANG / C.BANDE))): s = ch.long(t, q0); fil(r, s, y - y0, pxmm, FIL, g + i); tension(r, np.abs(y - y0) * .9, s, "point", g + i, np.sign(y - y0))
    dans = np.clip((RUB - a) * pxmm + .5, 0, 1); bord = np.exp(-(np.maximum(a - RUB, 0) / .60) ** 2) * (1 - dans); duv, nap = bruit("daim")(U, V, .2), B2(sm / 9, y / 6 + g); hr = .55 * np.sqrt(np.clip(1 - (a / (RUB + .12)) ** 2, 0, 1)) - .22 + .012 * duv + .05 * nap; r.h = r.h * (1 - dans) + dans * hr - .42 * bord; r.alb *= (1 - .62 * bord)[..., None]; r.teinte(dans, BLEU, .86); r.alb *= (1 + dans * (.09 * nap + .05 * duv))[..., None]; r.alb *= (1 - .45 * dans * np.clip(a / RUB, 0, 1) ** 6)[..., None]; r.occ = r.occ * (1 - .5 * bord) * (1 - .35 * dans * np.clip(a / RUB, 0, 1) ** 8); return r


RANG = C.RANG


def flanc(ch, t, q, U, V, pxmm):
    """Flanc bombe : plis de tension sous le ruban, longs plis souples qui descendent vers le bord roule, ourlet du bas."""
    c = ch.p.info["c"]; r = Rendu(np.shape(t)); x, e = ch.bords(t, q); s = ch.long(t, 0.0); cuir_nu(r, U, V, 4.0, pxmm, 1.0); tension(r, x + RANG, s, "ruban", 7); L = x + e; k = x / np.maximum(L, 1e-6); m = lisse(L, 25, 50); v = B2(s / 26 + .5 * B2(s / 60, k * 1.5), k * .8 + 5); r.h = r.h + .42 * m * np.sin(np.pi * np.clip(k, 0, 1)) * (1 - 1.25 * np.sqrt(v * v + .03)); ou = np.exp(-((e - 6.0) / .9) ** 2) * m; r.h = r.h - .30 * ou; r.occ = r.occ * (1 - .25 * ou) * (1 - .35 * np.exp(-e / 3.0) * m); return r


def dossier_centre(ch, t, q, U, V, pxmm):
    c = ch.p.info["c"]; r = Rendu(np.shape(t)); x, e = ch.bords(t, q); s = ch.long(t, 0.0); a = s - ch.long(c.t_reins, 0.0); b = s - ch.long(c.t_travers, 0.0); haut_ = lisse(a, -2, 2); cuir_nu(r, U, V, 5.0, pxmm, use=.7 * lisse(t, 110, 180) * lisse(t, 540, 460), grain=1 - .45 * haut_); perfore(r, x, a + 2.13, doux(e, 3.2, 3.8) * doux(a, 4.0, 4.6) * doux(np.abs(b), 4.0, 4.6) * lisse(t, c.L - 30, c.L - 34), pxmm); couture(r, e, 1.3, .8)
    for d, n in ((a, 11), (b, 12)): couture(r, d, 1.6, 1.0); tension(r, np.abs(d), x, "joint", n, np.sign(d))
    tension(r, e, s, "joint", 13); return r


def dossier_bourrelet(ch, t, q, U, V, pxmm):
    c = ch.p.info["c"]; r = Rendu(np.shape(t)); x, e = ch.bords(t, q); k = np.clip(q - 1, 0, 1); s = ch.long(t, 1.5); cuir_nu(r, U, V, 6.0, pxmm, use=.35 * lisse(t, 110, 180) * lisse(x, 80, 40)); couture(r, x, 1.3, .8); tension(r, x, s, "joint", 14); tension(r, e + RANG, ch.long(t, 2.0), "ruban", 15)
    for d, n in ((c.arc(t, k), 16), (c.reins(t, k), 17)): couture(r, d, 1.4, .9); tension(r, np.abs(d), x, "joint", n, np.sign(d))
    return r


def coque(ch, t, q, U, V, pxmm):
    """Dos du dossier autour du corps rigide : panneau rentre borde d'une rainure."""
    r = Rendu(np.shape(t)); cuir_nu(r, U, V, 7.0, pxmm, .7); x = np.abs(q); w = ch.lit(ch.P, t, q); W = np.abs(ch.lit(ch.P, t, np.full(np.shape(t), ch.q[-1])))[..., 0] / max(abs(ch.q[-1]), 1e-6); d = W * (1 - x); h = w[..., 1]; g = np.minimum(d - 17.0, 545 - h); a = doux(g, -.8, .8); r.h = r.h - .9 * a - 1.0 * np.exp(-(g / 1.2) ** 2); r.occ = r.occ * (1 - .4 * np.exp(-(g / 1.2) ** 2)); r.alb *= (1 - .16 * np.exp(-(g / 1.1) ** 2))[..., None]; r.rug = r.rug + .04; return r


def tete_bande(ch, t, q, U, V, pxmm):
    r = Rendu(np.shape(t)); P = ch.lit(ch.P, t, q); d = (1 - np.abs(q)) * 86.0; s = np.asarray(t) * 760.0; av = lisse(np.asarray(t) % 1.0, .30, .20); cuir_nu(r, U, V, 8.0, pxmm, use=.5 * av * lisse(np.abs(q), .8, .4)); couture(r, d, 1.3, 1.4); surpiqure(r, d - 5.0, s, pxmm); tension(r, d, s, "joint", 21); return r


def tete_joue(ch, t, q, U, V, pxmm):
    r = Rendu(np.shape(t)); d = ch.info_d(t, q); s = np.asarray(t) * 760.0; cuir_nu(r, U, V, 9.0, pxmm, 1.0); couture(r, d, 1.3, 1.4); surpiqure(r, d - 5.0, s, pxmm, dec=1.1); tension(r, d, s, "joint", 22); return r


def uni(ch, t, q, U, V, pxmm):
    r = Rendu(np.shape(t)); cuir_nu(r, U, V, 10.0, pxmm, .8); return r


def bras_bande(ch, t, q, U, V, pxmm):
    r = Rendu(np.shape(t)); d = (1 - np.abs(q)) * 21.0; cuir_nu(r, U, V, 11.0, pxmm, .9, use=.6); couture(r, d, 1.2, 1.2, 3.0, .5); surpiqure(r, d - 4.2, np.asarray(t), pxmm); return r


def bras_joue(ch, t, q, U, V, pxmm):
    r = Rendu(np.shape(t)); d = ch.info_d(t, q); cuir_nu(r, U, V, 12.0, pxmm, .9); couture(r, d, 1.2, 1.2, 3.0, .5); return r


def sangle(ch, t, q, U, V, pxmm):
    """Sangle tissee : armure en chevrons, trois rayures, lisieres, ourlets piques au bout."""
    S = ch.p.info["s"]; r = Rendu(np.shape(t)); x = np.asarray(q) * S.larg / 2; s = S.L - np.asarray(t); p = 1.55; ch_ = np.abs(((x / 5.2) % 2) - 1) * 5.2; tr = .5 + .5 * np.cos(2 * np.pi * (s + .55 * ch_) / p); fil = .5 + .5 * np.cos(2 * np.pi * x / .92); w = tr * .75 + .25 * fil; f = bruit("fin")(U, V); r.alb[:] = lin(SANGLE); ray = sum(np.clip((2.9 - np.abs(x - c)) * pxmm + .5, 0, 1) for c in (-11.5, 0, 11.5)); r.teinte(ray, RAYURE); r.alb *= (.70 + .34 * w + .03 * f)[..., None]; r.h = .13 * w; lis = np.clip((np.abs(x) - (S.larg / 2 - 1.5)) * pxmm + .5, 0, 1); r.h = r.h - .10 * lis; r.alb *= (1 - .10 * lis)[..., None]; r.rug = .74 + .06 * (1 - w); r.occ = 1 - .22 * (1 - w); cou = np.zeros(np.shape(t)); r.h = r.h + .5 * doux(s, 46, 45.2) * (1 - doux(s, 46.8, 46)) * 0
    zones = [(9.0, 34.0)] + ([(S.L - S.c.abscisse(1, -137 + 150 * .98) + 45, S.L - S.c.abscisse(1, -137 + 150 * .98) + 71)] if "harnais" in S.nom else [])
    for i, (a, b) in enumerate(zones):
        m = doux(s, a - .4, a + .4) * doux(s, b + .4, b - .4); r.h = r.h + .55 * m; r.teinte(m * (.55 if i else .0), RAYURE * .72); y = (s - a) / (b - a); dent = np.minimum.reduce([np.abs(x - 20.5 * np.sin(2 * np.pi * (y * k + f0) / 1.0)) / math.sqrt(1 + (20.5 * 2 * np.pi * k / (b - a)) ** 2 * .35) for k, f0 in ((2.0, 0), (2.0, .5))] + [np.abs(s - a - 2.2), np.abs(s - b + 2.2)]); z = np.exp(-(dent / .48) ** 2) * m * (np.abs(x) < 21.5) * (.6 + .4 * np.cos(2 * np.pi * (x + s) / 2.6)); r.h = r.h + .22 * z; r.teinte(z * .75, (66, 66, 70) if not i else (62, 62, 66))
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
    c = Champ(p, .7 if p.genre in ("bourrelet", "flanc", "centre", "ruban") else 2.0, 260 if p.genre in ("bourrelet", "flanc", "centre") else 121)
    if p.nom in ("tete_joue", "bras_joue"): c.info_d = _bord_joue(c)
    return c
