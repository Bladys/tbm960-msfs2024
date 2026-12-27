# -*- coding: utf-8 -*-
"""masque.py (geo.Piece, mm) : masque a oxygene de l'equipage dans sa coupelle, petit boitier du tuyau. Repere local : U vers la queue, V vers le haut le long de la garniture, W vers la cabine (W = 0 : garniture).
Formes lues sur EB655 (paroi droite) et 2206t_tbm_03 ; commandes : figure 7.11.2 du manuel."""
import math
import numpy as np
import pieces as P
from geo import Piece, somme, tra, rot
from formes import rect, adouci, rentre, balaye, souple, coude
from quincaillerie import boite, plaque, anneau_section
OVALE = (172.0, 128.0); COLL = (184.0, 140.0); CB = np.array([218.4, 50.0])      # trous et collerettes ; centre du petit boitier (au-dessus du premier hublot, note de `coque` du 24/12 21 h 50)
PARA = [(-28.5, 31.5), (43.5, 31.5), (28.5, -31.5), (-43.5, -31.5)]                              # ouverture du petit boitier


def ovale(l, h, n=36, e=2.5):
    t = 2 * np.pi * np.arange(n) / n; c, s = np.cos(t), np.sin(t); return np.stack([l / 2 * np.sign(c) * np.abs(c) ** (2 / e), h / 2 * np.sign(s) * np.abs(s) ** (2 / e)], 1)


def _anneaux(C, fin, ferme_fond=True):
    """Suite de contours (points 2D de meme nombre, w) : peau continue, fond ferme."""
    G = np.array([[(x, y, w) for x, y in c] for c, w in C]); p = P.nappe(G, fin, boucle=True); n = G.shape[1]; k = len(p.v) - n; f = P.bouche(n, k, 1); p.f += [tuple(g) for g in f]; p.uv += [[(p.v[i][0] + 2000, p.v[i][1]) for i in g] for g in f]; p.m += [fin] * len(f)
    f = P.bouche(n, 0, -1); p.f += [tuple(g) for g in f]; p.uv += [[(-p.v[i][0] + 2400, p.v[i][1]) for i in g] for g in f]; p.m += [fin] * len(f); return p


def _dense(q, s, m=2048):
    """Contour ferme adouci en longueur (ecart type s mm), m points a pas egal."""
    Q = np.vstack([q, q[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; t = np.arange(m) * L[-1] / m; F = np.fft.fft(np.interp(t, L, Q[:, 0]) + 1j * np.interp(t, L, Q[:, 1])); w = 2 * np.pi * np.fft.fftfreq(m, L[-1] / m); z = np.fft.ifft(F * np.exp(-.5 * (w * s) ** 2)); return np.stack([z.real, z.imag], 1)


def _au_cap(q, th):
    """Points d'un contour etoile aux caps th (radians)."""
    a = np.unwrap(np.arctan2(q[:, 1], q[:, 0])); r = np.hypot(q[:, 0], q[:, 1]); a, r = np.r_[a - 2 * np.pi, a, a + 2 * np.pi], np.tile(r, 3); R = np.interp(th, a, r); return np.stack([R * np.cos(th), R * np.sin(th)], 1)


def coupelle(n=132):
    """Coupelle noire : fond exterieur, collerette posee sur la garniture, puits. Elle suit le trou de `coque` mesure sur sa piece : ellipse de 169 x 125,5, coupee en biais en haut a l'avant par l'arceau.
    Contour sans pan visible : les n points sont serres la ou il tourne (moins de 5 degres d'un segment au suivant)."""
    X = np.array([-.714, .70]); C = COLL
    def o(l, h, c=1e9, e=2.0): q = ovale(l, h, 720, e); return _dense(q - np.maximum(q @ X - c, 0)[:, None] * X, 4.0)
    def bride(d, c):
        """Bord de la collerette, rogne en haut a l'avant : la moulure du plafond commence la."""
        q = o(C[0] - d, C[1] - d, c, 2.2); q[:, 1] = np.minimum(q[:, 1], np.interp(q[:, 0], [-75, -64, -56, -50, -42, -36], [70, 56.5, 54.5, 53.5, 57, 66]) - .4 * d); return _dense(q, 5.0)
    B = bride(0, 72.6); e = np.roll(B, -1, 0) - np.roll(B, 1, 0); a = np.arctan2(e[:, 1], e[:, 0]); tour = np.abs((np.roll(a, -1) - np.roll(a, 1) + np.pi) % (2 * np.pi) - np.pi) / 2; pas = np.linalg.norm(e, axis=1) / 2; g = np.convolve(np.tile(tour, 3), np.ones(41) / 41, "same")[2048:4096] + .0045 * pas; g = np.r_[0, np.cumsum(g)]; k = np.interp(np.arange(n) * g[-1] / n, g, np.arange(2049)); th = np.interp(k, np.arange(2049), np.unwrap(np.r_[np.arctan2(B[:, 1], B[:, 0]), np.arctan2(B[0, 1], B[0, 0])]))
    r = lambda q, w: (_au_cap(q, th), w)
    return _anneaux([r(o(132, 90), -50), r(o(156, 113), -36), r(o(164, 120.5, 67.8), .5), r(B, .5), r(B, 4.2), r(bride(5, 70.6), 6.6), r(o(163.5, 119.5, 66.4), 6.0), r(o(157.5, 114, 64.2), -10), r(o(150, 106.5, 61.6), -34), r(o(127, 84), -46)], "noir_mat")


def boitier():
    """Petit boitier en parallelogramme, creux."""
    c = np.array(adouci(PARA, 9, 9)) + CB; r = lambda d, w: (np.array(rentre(c, d)), w); return _anneaux([r(1.5, -46), r(-1.6, .5), r(-7, .5), r(-7, 2.2), r(-5.6, 3.6), r(-.6, 3.2), r(4.5, -42)], "noir_mat")


# ------------------------------------------------------------------ le masque
A_, B_ = np.array([-59.0, 23.0]), np.array([49.0, -41.0]); D_ = (B_ - A_) / np.linalg.norm(B_ - A_); E_ = np.array([-D_[1], D_[0]]); LG = float(np.linalg.norm(B_ - A_))
_i = lambda x, X, Y: float(np.interp(x, X, Y))


def plan_axe(s, e, w=0.0, b=0.0):
    """s : mm le long de l'axe du masque depuis A ; e : mm en travers ; b : pente de l'axe apres B."""
    q = A_ + D_ * s + E_ * e; return (q[0], q[1], w)


def visage(k=9, m=9):
    """Coquille grise du visage : section en dome qui s'elargit du nez au menton ; le dessous remonte vers le menton, qui passe par-dessus le bord de la coupelle ; nez releve, le harnais passe dessous (EB655)."""
    S = np.array([0, .035, .12, .28, .48, .70, .88, 1.0]); hw = np.interp(S, [0, .035, .12, .28, .48, .70, .88, 1], [6, 15, 26, 39, 45, 43, 36, 29]); hz = np.interp(S, [0, .035, .12, .28, .48, .70, .88, 1], [-8, 2, 12, 22, 28, 31, 31, 27]); bs = np.interp(S, [0, .12, .28, .48, .70, .88, 1], [-15, -15, -34, -30, 9.2, 9.7, 9.8]); ve = (1 - np.clip((bs + 34) / (hz + 34), 0, 1) ** (1 / .55)) ** (1 / 2.4); x = np.sin(np.linspace(-1, 1, k) * np.pi / 2); G = []
    for s, a, z, b, e in zip(S, hw, hz, bs, ve): G.append([plan_axe(s * LG, a * v, -34 + (z + 34) * (1 - abs(v) ** 2.4) ** .55 if abs(q) < 1 else b) for q, v in zip(x[::-1], x[::-1] * e)])
    p = P.nappe(np.array(G), "masque_gris"); d = P.nappe(np.array([[plan_axe(s * LG, a * v * e, b) for v in (-1, 1)] for s, a, b, e in zip(S, hw, bs, ve)]), "masque_gris", dec=600); O = [p, d]
    for i, sg in ((0, 1), (len(S) - 1, -1)): q = np.array(G[i]); f = tuple(range(k))[::-sg]; O.append(Piece().ajoute(q, [f], [[(900 + 200 * i + (q[j] - q[0]) @ np.array([*E_, 0]), q[j][2]) for j in f]], "masque_gris"))
    return somme(O)


def _M(s, e, w, ang=0.0):
    """Repere pose sur l'axe : X le long de l'axe, Y en travers, Z vers la cabine."""
    M = np.eye(4); M[:3, 0] = (*D_, 0); M[:3, 1] = (*E_, 0); M[:3, 3] = plan_axe(s, e, w); return M @ rot("Y", ang)


def regulateur():
    """Bloc noir du regulateur, dessus incline, etiquette, embase du tuyau."""
    G = []
    for s, a, z0, z1 in ((100, 24, 9.5, 25), (108, 28.5, 9.5, 35.2), (124, 31, 9.6, 36), (160, 31, 9.8, 37), (188, 27, 10.4, 34), (194, 23, 13, 30)): c = [(-a, z0 + 5), (-a, z1 - 7), (-a + 7, z1), (a - 7, z1), (a, z1 - 7), (a, z0 + 5), (a - 5, z0), (-a + 5, z0)]; G.append([plan_axe(s - 4, e, w) for e, w in c[::-1]])
    p = P.nappe(np.array(G), "noir_mat", boucle=True, bouts=(True, True))
    for sg in (1, -1): q = P.tour([(4.6, 27.0), (4.6, 31.0), (3.4, 31.2)], 8, "noir_mat", dessus=True); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = (*(D_ * sg), 0), (0, 0, 1), (*(-E_ * sg * -1), 0); M[:3, 1] = np.cross(M[:3, 2], M[:3, 0]); M[:3, 3] = plan_axe(154, 0, 21); p = p + q.T(M)
    return p


def ailette(sg, haut=False):
    """Ailette rouge, le long du regulateur. Repere propre : X le long de l'axe, Y vers l'exterieur du bloc, Z vers la cabine ; origine a son articulation cote visage."""
    c = [(0, -10), (34, -10.4), (41, -5), (41, 12), (35, 18), (6, 17), (0, 11)]; p = plaque(c, 9.0, 1.6, "rouge_vif"); M = np.array([[1, 0, 0, 0], [0, 0, sg, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]); return (p + somme([boite(29, 2.2, 0, 1.3, .6, .4, fin="rouge_vif").T(tra(20, -7 + 6 * i, 8.8)) for i in range(4)] if haut else [])).T(M)


def sobre(pts, pas=42.0, angle=.50):
    """Chemin lisse avec juste assez de sections : une tous les 42 mm en ligne droite, ou tous les 0,5 radian dans un coude."""
    c = np.asarray(souple(pts, 2.5)); d = np.diff(c, axis=0); l = np.linalg.norm(d, axis=1); t = d / l[:, None]; k = np.r_[0, np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1)), 0]; e = np.r_[0, np.cumsum(l / pas + (k[1:] + k[:-1]) / 2 / angle)]; n = max(2, int(math.ceil(e[-1]))); x = np.interp(np.linspace(0, e[-1], n + 1), e, np.arange(len(e))); return np.stack([np.interp(x, np.arange(len(c)), c[:, i]) for i in range(3)], 1)


def chemin_tuyau():
    e = np.array(plan_axe(188, 0, 21)); d = np.array([*D_, 0]); x, y = CB; return sobre([e, e + d * 16 + (0, 0, 1), (145, -85, 23), (178, -74, 22), (x - 21, -46, 19), (x - 12.5, -14, 16), (x - 13, y - 35, 14.5), (x - 13, y - 19, 6), (x - 12, y - 10, -10), (x - 11, y - 5, -33)])


def temoin():
    """Temoin de debit sur le tuyau (SIE-021, D sans dessin) : corps a fenetre et bague rouge cachee sous le manchon, qui glisse dans la fenetre quand l'oxygene passe. Rend (corps, bague, pose) ; Z le long du tuyau."""
    c = chemin_tuyau(); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; i = int(np.argmin(np.abs(c[:, 0] - 146))); g = lambda s: np.array([np.interp(s, L, c[:, k]) for k in range(3)]); t = g(L[i] + 11) - g(L[i] - 11); t /= np.linalg.norm(t); o = (g(L[i] + 11) + g(L[i] - 11) + g(L[i])) / 3; n = np.array([0, 0, 1.0]); n = n - (n @ t) * t; n /= np.linalg.norm(n); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(n, t), n, t, o
    co = P.tour([(7.4, -14), (11.4, -14), (11.4, -3), (10.5, -3), (10.5, -12.6), (9.1, -12.6), (9.1, 6), (11.4, 6), (11.4, 13), (7.4, 13)], 10, "noir_satin", fins=["noir_satin"] * 5 + ["verre_temoin"] + ["noir_satin"] * 3, dessus=False); ba = P.tour([(9.5, -12), (10.2, -12), (10.2, -3.6), (9.5, -3.6), (9.5, -12)], 10, "rouge_vif", dessus=False); return co, ba, M


def fils():
    """Tuyaux du harnais tresses en vert, embouts metal, collier, tuyau noir annele et cordon."""
    O = []; W0 = 4.0; t = lambda pts, r, n, fin, pas: O.append((balaye(sobre(pts), r, n, fin, lg=1e9), fin))
    t([(67, -1, 28), (64, 11, 23), (59, 24, 13), (49, 36, 6.5), (37, 45, 4.5), (26, 49, 4.5), (0, 50.5, 6.3), (-26, 45.5, 5), (-37.5, 40.6, -8), (-41.5, 37.6, -21), (-46, 31.5, -27.8), (-53, 21.5, -28.4), (-57, 9, -28), (-62, -3, -25), (-66, -14, -14), (-60, -26, -3), (-46, -37, 3), (-27, -48.5, 7.5), (-3, -56.4, 14.5)], 6.4, 8, "tresse_verte", 23); t([(24, 36, -16), (28.5, 33.5, 5), (34.5, 27, 19), (39.5, 17, 27), (44.5, 7, 29)], 6.2, 8, "tresse_verte", 17)          # la boucle du harnais part du regulateur, fait le tour de la coupelle et y revient
    for a, b in (((44, 8, 28.8), (54, -11.5, 27)), ((66.6, .5, 28), (71.5, -23, 27)), ((-5, -56.4, 13.9), (15, -53.5, 20))): O.append((balaye(np.array([a, b], float), 6.9, 10, "alu_satine", lg=1e9), "embout_mask"))
    O.append((balaye(np.array([(-4, 50.2, 6.3), (-17, 48.1, 6.0)], float), 7.6, 10, "collier_brun", lg=1e9), "collier")); e = np.array(plan_axe(188, 0, 21)); d = np.array([*D_, 0]); O.append((balaye(chemin_tuyau(), 8.6, 10, "tuyau_noir", lg=1e9), "tuyau_noir")); O.append((balaye(np.array([e - d * 1.0, e + d * 11]), 11.0, 14, "noir_satin", lg=1e9), "raccord")); return O


def boite_bruit():
    """Boitier du cordon (NOISE REDUCTION), dans le petit boitier."""
    return boite(20, 46, 0, 13, 5, 1.6, k=2, fin="noir_satin")


def pose_boite_bruit():
    M = np.eye(4); a = math.radians(-24); M[:3, 0], M[:3, 1] = (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0); M[:3, 3] = (CB[0] + 16, CB[1] + 1, -9); return M


def curseur(l, h, e, r=1.6, fin="noir_satin"): return boite(l, h, 0, e, r, .5, fin=fin)


def languette_n():
    """Languette N / 100% PUSH : bande plate de 30 mm avec un petit talon pour le pouce (figure 7.11.2, repere 2)."""
    return boite(30, 12, 0, 1.6, 1.4, .45, fin="noir_satin") + boite(3.0, 9, 1.6, 3.2, .8, .4, fin="noir_satin", dessous=False).T(tra(13.0, 0, 0))


def molette_urgence(n=20):
    """Molette EMERGENCY crantee, percee au centre pour PRESS TO TEST."""
    return P.tour([(10.5, 0), (10.5, 5.2), (9.6, 6.2), (6.6, 6.2), (6.6, 1.0)], n, "noir_satin", dessus=True, dessous=True, rayon=lambda t, i, r: r * (1 + (.05 if r > 9 and int(round(t * n / (2 * math.pi))) % 2 else 0)), a0=0.0)


def bouton_test(): return P.tour([(6.1, 0), (6.1, 6.0), (5.2, 7.0)], 12, "noir_brillant", dessus=True, dessous=True)


def glissiere_lunettes():
    """Curseur KEEP CLOSED WITHOUT GOGGLES, en selle sur l'arete du nez. Origine au milieu, X le long de l'axe."""
    v = np.linspace(-1, 1, 7); G = []
    for x, d in ((9.5, 0), (9.5, 2.2), (8, 3.4), (-8, 3.4), (-9.5, 2.2), (-9.5, 0)): G.append([(x + 3.5 * q * q, 27 * q, -9.5 * q * q - 1.2 + d + 3.2) for q in v])
    G = np.array(G); p = P.nappe(G, "gris_fonce"); d = P.nappe(np.array([G[-1], G[0]]), "gris_fonce", dec=200); O = [p, d]
    for j, sg in ((0, 1), (6, -1)): q = G[:, j]; f = tuple(range(6))[::sg]; O.append(Piece().ajoute(q, [f], [[(400 + 40 * j + q[i][0], q[i][2]) for i in f]], "gris_fonce"))
    return somme(O)


def curseur_nez():
    """Piece bleu gris au bout du nez, avec son cran."""
    p = P.coussin(38, 21, 9, [(0, -3), (0, 3.4), (3.0, 6.2)], k=2, fin="bleu_gris") + P.coussin(38, 21, 9, [(0, 3)], k=2, fin="bleu_gris").T(np.diag([1, 1, -1.0, 1])); return p + boite(7, 9, 0, 2.6, 1, .5, fin="bleu_gris").T(tra(-6, 0, 6.0))
