# -*- coding: utf-8 -*-
"""Decor Raystudio N530VX pose sur NOTRE avion, en vue de cote (a vers le nez, y vers le haut, pouces H). Tout est vectoriel : courbes lissees et contours.
couverture(a, y, cote) rend la part de blanc et de rouge en chaque point ; cote = 'g' (gauche, x > 0) ou 'd' (droite). Les textes se lisent toujours de gauche a droite pour qui regarde ce flanc."""
import numpy as np
import vecteur as V

# ------------------------------------------------------------------ couleurs (sRGB) : rouge = BaseColor_Rouge du dossier de l'utilisateur ; blanc et jaune releves sur ses planches
ROUGE, BLANC, JAUNE = (212, 8, 37), (235, 235, 235), (240, 208, 20)


def lin(c): c = np.asarray(c, float) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def spline(x, y, pente0=None, pente1=None):
    """spline cubique C2 (x croissant) ; pentes aux bouts facultatives. Rend une fonction."""
    x, y = np.asarray(x, float), np.asarray(y, float); n = len(x); h = np.diff(x); A = np.zeros((n, n)); b = np.zeros(n)
    for i in range(1, n - 1): A[i, i - 1], A[i, i], A[i, i + 1] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]; b[i] = 6 * ((y[i + 1] - y[i]) / h[i] - (y[i] - y[i - 1]) / h[i - 1])
    if pente0 is None: A[0, 0] = 1
    else: A[0, 0], A[0, 1] = 2 * h[0], h[0]; b[0] = 6 * ((y[1] - y[0]) / h[0] - pente0)
    if pente1 is None: A[-1, -1] = 1
    else: A[-1, -1], A[-1, -2] = 2 * h[-1], h[-1]; b[-1] = 6 * (pente1 - (y[-1] - y[-2]) / h[-1])
    m = np.linalg.solve(A, b)

    def f(q): q = np.asarray(q, float); i = np.clip(np.searchsorted(x, q) - 1, 0, n - 2); d, e, k = q - x[i], x[i + 1] - q, h[i]; return m[i] * e ** 3 / (6 * k) + m[i + 1] * d ** 3 / (6 * k) + (y[i] / k - m[i] * k / 6) * e + (y[i + 1] / k - m[i + 1] * k / 6) * d
    return f


def monotone(x, y):
    """interpolation monotone (Fritsch-Carlson) : pas de depassement ; pour les epaisseurs"""
    x, y = np.asarray(x, float), np.asarray(y, float); h = np.diff(x); d = np.diff(y) / h; m = np.r_[d[0], np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / np.where(d[:-1] + d[1:] == 0, 1, d[:-1] + d[1:]), 0), d[-1]]

    def f(q): q = np.clip(np.asarray(q, float), x[0], x[-1]); i = np.clip(np.searchsorted(x, q) - 1, 0, len(x) - 2); t = (q - x[i]) / h[i]; return (2 * t ** 3 - 3 * t ** 2 + 1) * y[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i] + (-2 * t ** 3 + 3 * t ** 2) * y[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1]
    return f


# ------------------------------------------------------------------ bandes : ligne du milieu (entre les deux bandes), distance r = -a depuis le plan de l'helice
MILIEU = ((14, -19.2), (31, -16.6), (47, -13.9), (62, -11.7), (78, -9.9), (89, -8.85), (108, -6.95), (128.5, -5.2), (150, -3.75), (172, -2.6), (193, -1.75), (215, -.95), (233, .25), (251.7, 2.05), (268, 4.35), (284, 7.35), (300, 11.3), (315, 16.0), (330, 21.9), (344, 28.8), (357.6, 36.7), (372, 46.6), (386, 58.3), (396, 68.0))
POINTE_H, POINTE_B = 14.5, 19.5                                                              # ou naissent la bande haute et la bande basse
EPAIS, ECART = 1.75, 4.3                                                                     # epaisseur d'une bande et distance entre leurs axes, constantes a partir de r = 90
ep = monotone((0, 2, 6, 12, 22, 36, 52, 75, 105), (0, .26, .56, .82, 1.06, 1.27, 1.45, 1.63, EPAIS)); ec = monotone((14, 20, 28, 40, 56, 74, 92), (1.5, 2.3, 3.0, 3.6, 4.0, 4.22, ECART))
_r = np.arange(13., 412., .05); _m = spline(*zip(*MILIEU))(_r); _t = np.gradient(_m, _r); _n = np.c_[-_t, np.ones(len(_r))] / np.sqrt(1 + _t ** 2)[:, None]                # normale vers le haut dans le plan (r, y)


def _bord(decal):
    """courbe parallele au milieu, a la distance decal(r) : rend y en fonction de r"""
    P = np.c_[_r, _m] + _n * decal[:, None]; o = np.argsort(P[:, 0]); return np.interp(_r, P[o, 0], P[o, 1])


BORDS = {}
for _k, _s, _p in (("haut", .5, POINTE_H), ("bas", -.5, POINTE_B)):
    _w = np.where(_r >= _p, ep(np.maximum(_r - _p, 0)), 0) / 2; BORDS[_k] = (_bord(_s * ec(_r) - _w), _bord(_s * ec(_r) + _w), _p)


def dans_bandes(a, y):
    """vrai si le point est dans une des deux bandes (bords exacts)"""
    r = -np.asarray(a); o = np.zeros(np.shape(r), bool)
    for b, h, p in BORDS.values(): o |= (r >= p) & (y > np.interp(r, _r, b)) & (y < np.interp(r, _r, h))
    return o


PIED = (-364., -300.)                                                                         # au pied de la derive, la tole devient presque horizontale : tracee de cote, une bande de 1,75 po y prenait 3 po
_lignes = {}


def ligne_peau(cote):
    """arbre des points (x, y, a) de la ligne mediane des deux bandes, posee sur la peau vue de cote"""
    if cote not in _lignes:
        import carte as K; from scipy.spatial import cKDTree
        X = K.lit()["x_" + cote]; H, W = X.shape; o = []; m = (_r > 292) & (_r < 376)
        for s in (.5, -.5):
            r, y = _r[m], _bord(s * ec(_r))[m]; px, py = K.px(-r, y); i, j = np.clip(np.floor(px).astype(int), 0, W - 1), np.clip(np.floor(py).astype(int), 0, H - 1); x = X[j, i]; P = np.c_[x, y, -r][x * (1 if cote == "g" else -1) > .05]; o.append(P[:1])
            for p, q in zip(P[:-1], P[1:]): k = int(np.ceil(np.linalg.norm(q - p) / .05)); o.append(p + (q - p) * (np.arange(1, k + 1) / k)[:, None])      # un point tous les 0,05 po, meme au raccord entre le cone de queue et la derive
        _lignes[cote] = cKDTree(np.concatenate(o))
    return _lignes[cote]


# N530VX tient entre le boudin de degivrage (a = -315 - .955 (y - 44)) et la charniere de la gouverne (a = -346.9 - .70 (y - 40)) [M]
# ------------------------------------------------------------------ textes et logo : (bord gauche pour le lecteur, ligne de base, hauteur), par cote
H_RS, H_R, H_IM = 4.85, 22.0, 6.5
POSES = {"rs": {"g": (-37.3, 1.25), "d": (-37.3 - 3.2 - V.LARGEUR_RS * H_RS / 100, 1.25)},
         "r": {"g": (-341.0, 58.3), "d": (-382.2, 58.3)},
         "im": {"g": (-320.75, 42.2), "d": (-320.75 - V.LARGEUR_IM * H_IM / 100, 42.2)}}
HAUT = dict(rs=H_RS, r=H_R, im=H_IM); PPI = dict(rs=200, r=110, im=180)                      # finesse des masques, en points par pouce
_c = {}


def traces(nom): return dict(rs=V.raystudio, r=V.logo, im=lambda: (V.immat()[0], []))[nom]()


def _masque(nom):
    if nom not in _c:
        b, r = traces(nom); h = HAUT[nom] / 100; p = PPI[nom]; L = dict(rs=V.LARGEUR_RS, r=V.LARGEUR_R, im=V.LARGEUR_IM)[nom] * h; W, H = int((L + 1) * p), int((HAUT[nom] + 1) * p); f = lambda q: np.c_[(q[:, 0] * h + .5) * p, (HAUT[nom] + .5 - q[:, 1] * h) * p]
        _c[nom] = [None if not k else (V.masque(k, W, H, f, sur=2) * 255).astype(np.uint8) for k in (b, r)] + [L]
    return _c[nom]


def couverture(a, y, cote, x=None):
    """parts (blanc, rouge) entre 0 et 1 aux points donnes (tableaux de meme forme)"""
    a, y = np.asarray(a, np.float64), np.asarray(y, np.float64); s = -1 if cote == "g" else 1; b, r = np.zeros(a.shape, np.float32), dans_bandes(a, y).astype(np.float32)
    if x is not None:                                                                       # largeur mesuree sur la peau, au pied de la derive seulement
        m = (a > PIED[0]) & (a < PIED[1])
        if m.any(): d, _ = ligne_peau(cote).query(np.c_[np.asarray(x, np.float64)[m], y[m], a[m]], distance_upper_bound=3.); r[m] = d < EPAIS / 2
    for nom in ("rs", "r", "im"):
        x0, y0 = POSES[nom][cote]; h = HAUT[nom]; L = dict(rs=V.LARGEUR_RS, r=V.LARGEUR_R, im=V.LARGEUR_IM)[nom] * h / 100; u, v = s * (a - x0), y - y0; m = (u > -.45) & (u < L + .45) & (v > -.45) & (v < h + .45)
        if not m.any(): continue
        mb, mr, _ = _masque(nom); p = PPI[nom]; i = np.round((u[m] + .5) * p - .5).astype(int); j = np.round((h + .5 - v[m]) * p - .5).astype(int)
        for k, d in ((mb, b), (mr, r)):
            if k is not None: H, W = k.shape; z = (i >= 0) & (i < W) & (j >= 0) & (j < H); q = np.zeros(len(i), np.float32); q[z] = k[j[z], i[z]] / 255; d[m] = np.maximum(d[m], q)
    return np.minimum(b, 1 - r), r


def boites(cote):
    """rectangles (a0, a1, y0, y1) qui contiennent tout le decor d'un cote, pour trier vite les triangles"""
    s = -1 if cote == "g" else 1; o = []
    for nom in ("rs", "r", "im"): x0, y0 = POSES[nom][cote]; L = _masque(nom)[2]; o.append((min(x0, x0 + s * L) - .6, max(x0, x0 + s * L) + .6, y0 - .6, y0 + HAUT[nom] + .6))
    for r in range(13, 411, 6): q = (_r >= r - .5) & (_r <= r + 6.5); o.append((-r - 6.6, -r + .6, min(BORDS["bas"][0][q].min(), BORDS["haut"][0][q].min()) - .4, max(BORDS["haut"][1][q].max(), BORDS["bas"][1][q].max()) + .4))
    return o


if __name__ == "__main__":
    from PIL import Image, ImageDraw
    import avion as A, carte as K
    M = K.lit()
    for c in "gd":
        I = K.gris(M, c).astype(np.float32); H, W = I.shape[:2]; yy, xx = np.mgrid[0:H, 0:W]; a = K.A0 - (xx + .5) / K.PPI; y = K.Y1 - (yy + .5) / K.PPI; b, r = couverture(a, y, c); g = M["g_" + c] >= 0; x = np.abs(M["x_" + c]) < 30; k = (g & x)[..., None]; N = I * .30; J = np.where(k, N * (1 - (b + r)[..., None]) + b[..., None] * np.array(BLANC) + r[..., None] * np.array(ROUGE), I); J = J.astype(np.uint8)
        if c == "d": J = J[:, ::-1]                                                         # vue de droite : nez a droite
        Image.fromarray(J).save(A.TRAVAIL + "/pose_%s.png" % c)
    print("RAYSTUDIO %.1f x %.1f po, R %.1f x %.1f po, N530VX %.1f x %.1f po" % (V.LARGEUR_RS * H_RS / 100, H_RS, V.LARGEUR_R * H_R / 100, H_R, V.LARGEUR_IM * H_IM / 100, H_IM)); print({k: v for k, v in POSES.items()})
