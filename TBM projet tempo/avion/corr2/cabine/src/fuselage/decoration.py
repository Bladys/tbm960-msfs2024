# -*- coding: utf-8 -*-
"""Decoration Sirocco rouge du TBM 960 sur le fuselage et la derive : argent dessus, bande rouge, ventre noir brillant, trainees claires, filets blancs. Elle prolonge celle du capot (peindre_moteur.py).
Lignes relevees sur quatre photos calees, a gauche (F-HAHF, N330KT) et a droite (N961PG) : elles concordent a 0,5 po pres [M]. Coordonnees (a, y) en pouces dans H, identiques a droite et a gauche.
peint(X, pas) : X = positions (n, 3) dans H (x, y, a), pas = taille d'un pixel en pouces -> (indices de couleur, poids) par couches ; couleur(X, pas) -> couleur lineaire, rugosite, metal."""
import numpy as np
from peindre_moteur import PEINTURE

BANDE_HAUT = [(-60.0, -9.4), (-73.15, -7.59), (-84.3, -5.4), (-92.0, -3.95), (-101.2, -2.1), (-115.2, .2), (-125.7, 1.8), (-140.5, 4.3), (-159.3, 7.35), (-178.2, 10.75), (-195.6, 13.35), (-208.5, 15.4), (-222.0, 17.45), (-237.5, 19.6), (-252.1, 21.2)]
BANDE_BAS = [(-60.0, -13.2), (-73.15, -11.27), (-82.2, -10.2), (-90.9, -9.0), (-98.5, -7.9), (-105.0, -6.8), (-114.5, -5.4), (-126.3, -3.7), (-140.5, -1.3), (-150.0, .2), (-159.3, 1.6), (-172.5, 3.6), (-184.5, 5.4), (-195.8, 7.1), (-208.0, 8.7), (-217.6, 10.0), (-225.5, 11.3)]
NOIR_AR = [(-225.5, 11.3), (-241.8, 13.25), (-257.0, 15.4), (-265.5, 16.9), (-275.8, 18.4), (-289.7, 20.0), (-299.6, 20.5), (-306.0, 20.4), (-312.3, 19.9), (-320.8, 18.7), (-329.8, 17.0), (-339.0, 14.7), (-345.5, 12.8), (-350.3, 11.2), (-355.1, 9.4), (-359.0, 7.4), (-364.0, 4.0)]
ROUGE_AR = [(-280.0, 23.7), (-290.0, 23.95), (-299.0, 24.2), (-305.6, 24.1), (-313.3, 23.5), (-321.6, 22.45), (-330.0, 20.8), (-339.0, 18.4), (-349.8, 14.95), (-357.4, 12.0), (-362.4, 9.9), (-368.0, 6.6), (-373.0, 2.5)]
ESSE_AV = [(33.0, -270.5), (31.1, -266.0), (29.3, -263.3), (26.3, -259.7), (24.0, -256.3), (21.2, -252.0), (17.9, -246.1), (15.25, -240.6), (13.5, -235.4), (12.15, -230.5), (11.3, -225.5)]        # (y, a)
ESSE_AR = [(33.0, -306.5), (29.9, -301.3), (27.5, -296.0), (24.4, -291.0), (22.0, -286.4), (20.2, -280.8), (18.15, -274.2)]
DIAG_HAUT = [(-66.9, 5.25), (-69.1, 5.22), (-70.8, 5.01), (-72.2, 4.76), (-73.5, 4.40), (-75.75, 3.65), (-77.6, 2.85), (-79.7, 1.85), (-82.1, .61), (-84.5, -.67), (-86.9, -1.98), (-89.3, -3.26), (-91.7, -4.50), (-94.8, -6.06), (-98.4, -7.99), (-103.1, -10.55), (-106.6, -12.51), (-112.0, -15.1), (-119.5, -18.9), (-126.5, -22.5), (-139.5, -29.0)]      # (a, y), bord du haut de la trainee, releve sur F-HAHF
DIAG_BAS = [(5.2, -66.6), (4.0, -69.0), (2.3, -71.3), (.3, -74.2), (-1.4, -77.3), (-5.4, -84.3), (-9.3, -91.0), (-13.5, -98.2), (-17.3, -105.3), (-22.7, -115.1), (-29.0, -127.0)]
FILET2 = [(-99.0, -11.35), (-103.4, -10.65), (-114.5, -8.9), (-120.5, -7.9), (-127.0, -6.7), (-140.5, -4.5), (-149.0, -3.4), (-159.3, -1.7), (-172.7, .1), (-184.0, 1.6), (-190.7, 2.35), (-195.5, 2.55)]
FAUCILLE = [(-195.5, 2.55), (-198.6, 2.5), (-201.5, 2.1), (-205.0, 1.15), (-209.4, -.5), (-213.9, -2.7), (-218.9, -5.35), (-224.5, -8.6), (-231.1, -12.4), (-235.2, -14.8), (-238.0, -16.4), (-233.8, -15.6), (-228.4, -14.1), (-220.3, -10.8), (-214.5, -7.9), (-210.5, -5.6), (-206.0, -3.3), (-200.4, -.2)]
SANGLE_AR = [(20.5, -235.0), (19.2, -238.3), (18.6, -239.7), (17.0, -244.0), (15.8, -246.6), (14.2, -249.5), (12.4, -252.2), (10.5, -253.9), (8.0, -255.5), (4.0, -256.3), (0.0, -256.4), (-4.0, -256.3), (-8.0, -255.5)]      # (|x|, a) : bande claire qui traverse le ventre, de la pointe de la faucille gauche a celle de la droite ; moyenne de F-HAHF et de la photo de vol du guide du TBM 960 (page 5), a 1 po pres sur le flanc et 1,5 po vers l'axe [M]
SANGLE_AV = [(20.5, -236.9), (19.2, -238.4), (18.25, -239.6), (17.3, -240.8), (16.2, -242.0), (14.3, -243.8), (12.5, -245.3), (11.3, -246.0), (8.0, -246.6), (4.0, -246.6), (0.0, -246.5), (-4.0, -246.6), (-8.0, -246.6)]
TRAIT = [(-308.4, 24.25), (-321.0, 25.45), (-332.7, 26.35), (-347.5, 27.0), (-358.0, 27.2), (-350.0, 26.5), (-340.0, 25.6), (-327.0, 24.2), (-321.5, 23.6), (-317.2, 23.1), (-313.0, 23.65)]
FLAMME = [(-300.5, 29.4), (-302.4, 30.3), (-309.1, 33.5), (-316.2, 36.9), (-323.0, 40.1), (-329.8, 42.8), (-337.3, 45.8), (-343.6, 47.8), (-351.3, 49.6), (-347.4, 47.7), (-344.3, 46.0), (-339.9, 43.5), (-335.6, 40.7), (-331.9, 37.9), (-328.2, 34.5), (-325.1, 31.8), (-323.0, 29.0), (-321.0, 26.0)]
CLAIR = [(-328.0, 61.3), (-331.5, 66.0), (-343.2, 65.5), (-350.2, 65.6), (-347.1, 64.8), (-343.3, 63.9), (-338.3, 62.7)]
RUBAN = [(-355.0, 66.4), (-360.2, 68.4), (-365.9, 70.7), (-372.2, 74.1), (-379.1, 77.7), (-385.5, 81.9), (-393.5, 86.8), (-391.5, 78.2), (-389.0, 78.4), (-381.8, 75.7), (-375.4, 72.6), (-369.1, 69.9), (-362.7, 68.0)]
VOILE = [(-356.2, 50.7), (-362.6, 51.5), (-369.7, 51.7), (-380.5, 51.2), (-378.5, 47.0), (-376.2, 47.3), (-369.8, 48.5), (-363.3, 49.9)]
LOGO = {1: (-331.5, 56.27), -1: (-355.4, 56.89)}                                     # ligne de base du logo de la derive : a de l'origine (il se lit de gauche a droite des deux cotes), y ; F-HAHF a gauche, N961PG a droite, photos redressees
INCLINE = .42                                                                     # penche des lettres
FILET = .22                                                                       # largeur des filets blancs, en pouces


_T = {}


def _table(P, rang):
    """ligne brisee -> courbe lisse (table fine) : moindres carres penalises sur la derivee seconde, sans oscillation, a moins de 0,15 po des points releves."""
    k = (id(P), rang)
    if k not in _T:
        Q = np.asarray(P, float); Q = Q[np.argsort(Q[:, rang])]; x, y = Q[:, rang], Q[:, 1 - rang]; n = max(80, int((x[-1] - x[0]) / .25)); g = np.linspace(x[0], x[-1], n); h = g[1] - g[0]; i = np.clip(((x - g[0]) / h).astype(int), 0, n - 2); t = (x - g[i]) / h
        A = np.zeros((len(x), n)); A[np.arange(len(x)), i] = 1 - t; A[np.arange(len(x)), i + 1] = t; D = np.zeros((n - 2, n)); r = np.arange(n - 2); D[r, r] = D[r, r + 2] = 1; D[r, r + 1] = -2; D /= h ** 2; lam = 18.0
        _T[k] = (g, np.linalg.solve(A.T @ A + lam * h * D.T @ D + 1e-9 * np.eye(n), A.T @ y))
    return _T[k]


def _interp(P, v, rang=0):
    g, y = _table(P, rang); return np.interp(v, g, y)


def _pente(P, v, rang=0):
    e = .6; return (_interp(P, v + e, rang) - _interp(P, v - e, rang)) / (2 * e)


def _bord(P, a, y):
    """distance signee (> 0 au-dessus) a une ligne y = f(a)."""
    return (y - _interp(P, a)) / np.sqrt(1 + _pente(P, a) ** 2)


def _bord_a(P, a, y):
    """distance signee (> 0 vers l'avant) a une ligne a = f(y), donnee en (y, a)."""
    return (a - _interp(P, y)) / np.sqrt(1 + _pente(P, y) ** 2)


def _poly(P, a, y, lot=400000):
    """distance signee (> 0 dedans) a un polygone (a, y) lisse."""
    P = _lisse(P); D = np.full(len(a), -99.0, np.float32); m = (a > P[:, 0].min() - 1) & (a < P[:, 0].max() + 1) & (y > P[:, 1].min() - 1) & (y < P[:, 1].max() + 1); I = np.nonzero(m)[0]; Q = np.roll(P, -1, 0) - P; L = (Q ** 2).sum(1)
    for i in range(0, len(I), lot):
        k = I[i:i + lot]; X = np.stack([a[k], y[k]], 1)[:, None] - P; t = np.clip((X * Q).sum(2) / L, 0, 1); d = np.sqrt(((X - t[..., None] * Q) ** 2).sum(2)).min(1); x, yy = X[..., 0], X[..., 1]; y1 = yy - Q[:, 1]
        c = (yy > 0) != (y1 > 0); q = np.where(np.abs(Q[:, 1]) < 1e-9, 1e-9, Q[:, 1]); dedans = (c & (x < Q[:, 0] * yy / q)).sum(1) % 2 == 1; D[k] = np.where(dedans, d, -d)
    return D


_L = {}


def _lisse(P):
    """arrondit une ligne brisee fermee sans toucher aux pointes (angle vif) : subdivision de Chaikin partout ou l'angle est ouvert."""
    c = id(P)
    if c not in _L:
        Q = np.asarray(P, float)
        for _ in range(2):
            n = len(Q); u = Q - np.roll(Q, 1, 0); v = np.roll(Q, -1, 0) - Q; co = (u * v).sum(1) / np.maximum(np.linalg.norm(u, axis=1) * np.linalg.norm(v, axis=1), 1e-9); R = []
            for i in range(n):
                if co[i] < .55: R.append(Q[i])
                else: R += [Q[i] - .25 * u[i], Q[i] + .25 * v[i]]
            Q = np.array(R)
        _L[c] = Q
    return _L[c]


_M = {}


def _logo():
    """Masques TBM et 960 non inclines, 60 pixels par pouce, marge 1 po ; formes relevees sur N961PG redressee."""
    if not _M:
        from PIL import Image, ImageDraw
        q, g = 60, 4; T = lambda: Image.new("L", (int(23 * q * g), int(4.4 * q * g)), 0); Z = lambda P: [((1 + u) * q * g, (3.4 - v) * q * g) for u, v in P]; M = T(); d = ImageDraw.Draw(M); R = lambda u0, v0, u1, v1, c=255: d.polygon(Z([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]), fill=c)
        R(.39, 1.60, 6.10, 2.25); R(2.70, 0, 3.75, 1.7)                                                                # T
        d.polygon(Z([(6.67, 0), (12.05, 0), (12.45, .25), (12.62, .62), (12.60, .95), (12.42, 1.14), (12.62, 1.36), (12.68, 1.70), (12.68, 2.25), (6.67, 2.25)]), fill=255)            # B
        for v0, v1 in ((.52, .96), (1.42, 1.86)): d.polygon(Z([(7.72, v0), (11.55, v0), (11.78, v0 + .16), (11.78, v1 - .10), (11.65, v1), (7.72, v1)]), fill=0)
        d.polygon(Z([(13.35, 0), (14.40, 0), (14.40, 1.56), (15.95, 1.56), (15.95, 0), (17.0, 0), (17.0, 1.56), (18.60, 1.56), (18.60, 0), (19.65, 0), (19.65, 1.80), (19.52, 2.08), (19.25, 2.25), (13.35, 2.25)]), fill=255)        # M
        N = T(); d = ImageDraw.Draw(N); W, H, e, ry = 2.75, 2.36, .36, .52; k = ry - e / 2; b, h, m = W - e / 2, H - e / 2, 1.38; c = lambda x, y, s, f: [(x + k * np.cos(w), y + k * np.sin(w)) for w in np.radians(np.linspace(s, f, 9))]
        six = [(W + .15, h)] + c(e / 2 + k, h - k, 90, 180) + c(e / 2 + k, e / 2 + k, 180, 270) + c(b - k, e / 2 + k, 270, 360) + c(b - k, m - k, 0, 90) + [(e / 2, m)]; zero = c(e / 2 + k, h - k, 90, 180) + c(e / 2 + k, e / 2 + k, 180, 270) + c(b - k, e / 2 + k, 270, 360) + c(b - k, h - k, 0, 90); zero = zero + zero[:2]
        for u, L in ((12.35, [(W - x, H - y) for x, y in six]), (15.60, six), (18.92, zero)): d.line(Z([(u + x, y) for x, y in L]), fill=255, width=round(e * q * g), joint="curve")
        for n, i in (("tbm", M), ("960", N)): _M[n] = np.asarray(i.resize((i.width // g, i.height // g), Image.LANCZOS), np.float32) / 255
    return _M


def _marque(nom, x, a, y, pas):
    """couverture 0..1 d'un des deux mots du logo."""
    from scipy import ndimage as ND
    g = np.where(x > 0, LOGO[1][0] - a, a - LOGO[-1][0]); v = y - np.where(x > 0, LOGO[1][1], LOGO[-1][1]) + (2.88 if nom == "960" else 0); u = g - INCLINE * v; o = np.zeros(len(a), np.float32); k = (u > -.9) & (u < 21.9) & (v > -.9) & (v < 3.3); M = _logo()[nom]; p = float(np.median(pas)) if np.ndim(pas) else pas
    if k.any(): o[k] = ND.map_coordinates(ND.gaussian_filter(M, 60 * p * .35), [(3.4 - v[k]) * 60 - .5, (1 + u[k]) * 60 - .5], order=1)
    return o


def couches(X, pas=.05, derive=True):
    """[(nom de peinture, couverture 0..1)] de bas en haut. X : (n, 3), pas : largeur d'un pixel (scalaire ou (n,)), pour des bords nets sans crenelage.
    derive=False : ces points sont sur la peau du fuselage, meme au ras de l'arete dorsale (la hauteur seule ne suffit pas a les separer)."""
    x, y, a = (np.asarray(X[:, i], np.float32) for i in range(3)); c = lambda d: np.clip(.5 + d / np.maximum(pas, 1e-3), 0, 1).astype(np.float32); et = np.minimum
    pied = np.interp(-a, [250, 255, 264, 270, 276, 285, 302, 324, 341, 362, 380], [33.02, 32.87, 32.55, 32.32, 32.05, 31.45, 30.3, 28.9, 27.9, 26.6, 26.0]); der = (a < -250) & (y > pied - .05) & (np.abs(x) < 6) & bool(derive)       # derive et arete dorsale, toutes argent
    f = ~der; un = lambda d: np.where(f, c(d), 0); L = [("argent", None)]
    bas, haut = _bord(BANDE_BAS, a, y), _bord(BANDE_HAUT, a, y); na, ra = _bord(NOIR_AR, a, y), _bord(ROUGE_AR, a, y); ea, er = _bord_a(ESSE_AV, a, y), _bord_a(ESSE_AR, a, y); av = a > -225.5
    esse = np.where(~av, et(FILET / 2 - ea, er + FILET / 2), -9)                                          # trainee claire en S : entre ses deux bords, au-dessus du noir
    noir = np.where(av, -bas, -na); rouge = np.where(a > -253, et(et(bas, -haut), ea), -9); arr = np.where(a < -270, et(et(-ra, na), -er), -9)
    L += [("blanc", un(et(esse, na))), ("blanc", un(np.where((np.abs(x) < 9) | (a > -340), _poly(TRAIT, a, y), -9))), ("rouge", un(rouge)), ("noir", un(noir)), ("rouge", un(arr))]      # la trainee passe sous la bande rouge arriere : aucun filet argent entre les deux
    bn = np.where(av, bas, na); L.append(("blanc", un(FILET / 2 - np.abs(bn - FILET / 2))))                     # filet le long du noir
    L.append(("blanc", un(et(FILET / 2 - np.abs(ea), np.where((a < -225) & (y < 21.4), na, -9))))); L.append(("blanc", un(et(FILET / 2 - np.abs(er), np.where((a < -274) & (y < 24.1), na, -9)))))
    L.append(("blanc", un(et(FILET / 2 - np.abs(_bord(FILET2, a, y)), et(-99.0 * 0 + (-a - 97.5), a + 196.0)))))
    fa = _poly(FAUCILLE, a, y); L += [("blanc", un(fa + FILET)), ("rouge", un(fa))]
    d = et(_bord_a(DIAG_BAS, a, y) * -1, -_bord(DIAG_HAUT, a, y)); d = np.where((y < 5.3) & (a > -141) & (a < -66), d, -9); L.append(("blanc", un(d)))
    sg = np.where(y < -10, et(-_bord_a(SANGLE_AV, a, np.abs(x)), _bord_a(SANGLE_AR, a, np.abs(x))), -9); L.append(("blanc", un(sg)))
    if der.any():
        w = lambda P: np.where(der, c(_poly(P, a, y)), 0); L += [("rouge", np.where(y > pied - .05, w(FLAMME), 0)), ("blanc", w(CLAIR)), ("rouge", w(RUBAN)), ("blanc", w(VOILE)), ("noir", np.where(der, _marque("tbm", x, a, y, pas), 0)), ("rouge", np.where(der, _marque("960", x, a, y, pas), 0))]
    return L


def couleur(X, pas=.05, derive=True):
    """(couleur lineaire (n, 3), rugosite (n,), metal (n,))"""
    n = len(X); C = np.zeros((n, 3), np.float32); R = np.zeros(n, np.float32); M = np.zeros(n, np.float32)
    for nom, w in couches(X, pas, derive):
        c, r, m = PEINTURE[nom]; w = np.ones(n, np.float32) if w is None else w; C += (np.array(c, np.float32) - C) * w[:, None]; R += (r - R) * w; M += (m - M) * w
    return C, R, M


if __name__ == "__main__":
    # apercu : profil gauche et derive, en projection laterale
    import sys, os
    from PIL import Image
    a = np.arange(-60, -404, -.12); y = np.arange(106, -34, -.12); A, Y = np.meshgrid(a, y); c = -1 if len(sys.argv) > 2 else 1; X = np.stack([c * np.where((A < -250) & (Y > 33.05 - .0 * A) | (A < -285) & (Y > 31), 2.0, 20.0).ravel(), Y.ravel(), A.ravel()], 1); C, _, _ = couleur(X.astype(np.float32), .12)
    im = np.clip(C, 0, 1); im = np.where(im <= .0031308, im * 12.92, 1.055 * im ** (1 / 2.4) - .055).reshape(len(y), len(a), 3); Image.fromarray((im * 255).astype(np.uint8)).save(sys.argv[1]); print("ecrit", sys.argv[1], im.shape)
