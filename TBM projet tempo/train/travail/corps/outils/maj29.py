# -*- coding: utf-8 -*-
"""Refonte de la jupe (ventre rond puis evasement continu, tableau d'angles), des longerons, des oreilles, de la nervure du phare, de la patte du bras et du bossage de la valve,
d'apres les mesures t71 a t84 sur la fonderie demontee et sur les photos du 960."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


def bloc(a, b, neuf):
    """Remplace tout ce qui va du repere a (compris) au repere b (non compris)."""
    global s
    assert s.count(a) == 1 and s.count(b) == 1, (s.count(a), s.count(b), a[:60], b[:60]); i, j = s.index(a), s.index(b); assert i < j; s = s[:i] + neuf + s[j:]


bloc("R_OREILLE_D, R_OREILLE_G = ", "def _ame(P):", '''R_OREILLE_D, R_OREILLE_G = 1.14, .86              # bouts ronds des deux oreilles ; leurs bords s'ecartent ensuite vers le fut [C]
X_OREILLE_D, X_OREILLE_G = (-2.78, -1.52), (.47, 1.45)      # joues : a droite face exterieure lue a -2,78 sur le 960 [P] et -2,65 sur la fonderie [C]
Y_BORD = K.Y_JUPE + .24                           # bord bas de la jupe : 1,19 au-dessus de l'axe haut du compas et 1,96 sous le boulon bas du phare, sur les trois photos [P]
R_BOUCHE = 2.30                                   # ouverture de la jupe
# Rayon exterieur de la jupe selon l'angle (0 devant, + a gauche), lu par triangulation sur la fonderie demontee [C] et ramene au 960 [P] :
# (angle, ventre rond, paroi basse, haut et bas de l'evasement, evasement residuel par pouce jusqu'au bord). Devant, la paroi laisse .04 a l'index du collier tournant.
JUPE = [(-180, 2.12, 2.39, 15.70, 15.00, 0), (-160, 2.11, 2.39, 15.72, 15.00, .02), (-140, 2.09, 2.40, 15.80, 15.02, .05), (-120, 2.06, 2.39, 15.92, 15.12, .10), (-103, 2.05, 2.37, 16.00, 15.25, .16), (-88, 2.045, 2.365, 16.00, 15.30, .16),
        (-64, 2.07, 2.46, 16.10, 15.15, .04), (-45, 2.09, 2.49, 16.15, 15.15, 0), (-30, 2.09, 2.49, 16.25, 15.22, 0), (0, 2.09, 2.49, 16.20, 15.22, 0), (30, 2.09, 2.49, 16.25, 15.22, 0), (45, 2.09, 2.49, 16.15, 15.15, 0),
        (64, 2.07, 2.50, 16.10, 15.10, 0), (100, 2.05, 2.52, 15.78, 15.00, 0), (112, 2.06, 2.52, 15.72, 15.02, 0), (128, 2.08, 2.47, 15.68, 15.03, 0), (146, 2.10, 2.41, 15.68, 15.00, 0), (160, 2.11, 2.39, 15.70, 15.00, 0)]


def _s(t):
    """Transition douce de 0 a 1 et sa derivee."""
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t), 6 * t * (1 - t)


def _corne(r, d, s=1):
    """Point (Z, X) d'une corne de butee : r le long du flanc de l'index braque a 28 degres, d = ecart a ce flanc. s = cote."""
    return -.148 + .883 * r - .469 * d, s * (.278 + .469 * r + .883 * d)


def _i2v(a, b, r):
    """fonte._i2 avec un rayon d'arete qui varie d'un point a l'autre."""
    return np.minimum(-r, np.maximum(a, b)) + np.hypot(np.maximum(r + a, 0), np.maximum(r + b, 0))


def _u2v(a, b, r):
    """fonte._u2 avec un rayon de conge qui varie d'un point a l'autre."""
    return np.maximum(r, np.minimum(a, b)) - np.hypot(np.maximum(r - a, 0), np.maximum(r - b, 0))


def _pres(f, lo, hi, m=.8):
    """f n'est calcule que pres de sa boite lo-hi ; plus loin que m, la distance a la boite suffit."""
    lo, hi = np.array(lo, float), np.array(hi, float)

    def g(P):
        q = np.maximum(np.maximum(lo - P, P - hi), 0); d = np.sqrt((q * q).sum(1)); n = d < m
        if n.any(): d[n] = f(P[n])
        return d
    return g


_ANGLES = np.arange(-180.0, 181.0)


def _tables():
    """Colonnes de JUPE sur une grille d'un degre, lissees sur une quinzaine de degres."""
    T = np.array(JUPE, float); a = np.r_[T[:, 0] - 360, T[:, 0], T[:, 0] + 360]; g = np.arange(-24.0, 25.0); w = np.exp(-(g / 7.0) ** 2 / 2); w /= w.sum()
    return [np.convolve(np.interp(np.arange(-204.0, 205.0), a, np.tile(c, 3)), w, "valid") for c in T.T[1:]]


_JUPE = _tables()


def _rayon(P):
    """Rayon exterieur du fut et de la jupe a l'angle et a la hauteur de chaque point, et sa pente suivant Y.
    La jupe part d'un pli net, plus bas devant que sur les flancs, s'arrondit en un ventre, puis s'evase jusqu'a la paroi basse [P] [C]."""
    x, y, z = P.T; v, dv = _s((y - 27.0) / 1.15); R = K.R_CORPS + .25 * v; D = .25 * dv / 1.15; m = y < 18.1
    if m.any():
        x, y, z = x[m], y[m], z[m]; a = np.degrees(np.arctan2(x, z)); rb, rm, ys, yp, k = (np.interp(a, _ANGLES, c) for c in _JUPE); c = np.clip(z / np.maximum(np.hypot(x, z), 1e-6), 0, 1)
        L = .85 - .15 * c * c; t = (17.58 + .28 * (1 - c) - y) / L; q = np.sqrt(t * t + .0064); t, dt = (t + q) / 2, (1 + t / q) / 2; dt = np.where(t < 1, dt, 0); t = np.minimum(t, 1)
        e, de = _s((ys - y) / (ys - yp)); w = yp - y; q = np.sqrt(w * w + .02)
        R[m] += (rb - K.R_CORPS) * t * (2 - t) + (rm - rb) * e + k * (w + q) / 2; D[m] -= (rb - K.R_CORPS) * 2 * (1 - t) * dt / L + (rm - rb) * de / (ys - yp) + k * (1 + w / q) / 2
    return R, D


def _fut(P):
    """Fut et jupe de revolution deformee, fermes en bas et en haut."""
    R, D = _rayon(P); y = P[:, 1]; d = (np.hypot(P[:, 0], P[:, 2]) - R) / np.sqrt(1 + D * D)
    return fd._i2(fd._i2(d, Y_BORD - .5 - y, .05), y - K.Y_SOMMET - .07, .24)


# longerons plats des deux flancs [C], visibles aussi sur la photo officielle [P] : bords arriere et avant (Z) selon la hauteur
BANDE = dict(y=(13.4, 14.4, 15.3, 15.7, 16.4, 17.4, 18.3, 19.5, 21.0, 24.0, 26.0),
             d=((.10, .06, -.02, -.05, -.10, -.13, -.16, -.22, -.28, -.33, -.35), (.66, .64, .59, .51, .42, .37, .35, .32, .29, .25, .24)),
             g=((-.20, -.20, -.20, -.20, -.20, -.20, -.21, -.25, -.30, -.35, -.36), (.32, .32, .32, .32, .32, .32, .32, .30, .27, .23, .22)))


def _bande(s):
    """Longeron d'un flanc : a droite il descend jusqu'au bord en suivant l'evasement ; a gauche il s'ouvre en trompette sur le dessus de la boite [P]."""
    Y = np.arange(13.4, 26.01, .02); g = np.exp(-(np.arange(-12, 13) * .02 / .06) ** 2 / 2); ar, av = BANDE["d" if s < 0 else "g"]
    if s < 0: X = _rayon(np.stack([-np.ones(len(Y)), Y, 0 * Y], 1))[0]; X = (X + 1.84 + np.sqrt((X - 1.84) ** 2 + .0009)) / 2
    else: X = np.interp(Y, (16.0, 16.3, 16.46, 16.6, 16.82, 17.05, 17.27, 17.41, 17.6, 17.75), (2.62, 2.56, 2.45, 2.31, 2.20, 2.14, 2.07, 1.98, 1.88, 1.845))
    X = np.convolve(np.pad(X, 12, mode="edge"), g / g.sum(), "valid"); pente = np.gradient(X, .02)

    def f(P):
        y = P[:, 1]; x = s * P[:, 0]; a, b = np.interp(y, BANDE["y"], ar), np.interp(y, BANDE["y"], av)
        d = fd._i2((x - np.interp(y, Y, X)) / np.sqrt(1 + np.interp(y, Y, pente) ** 2), np.abs(P[:, 2] - (a + b) / 2) - (b - a) / 2, .05); d = fd._i2(d, 1.1 - x, .02); return fd._i2(d, y - 25.0 if s < 0 else np.maximum(y - 25.0, 16.0 - y), .02)
    return f


def _jupe(f):
    """Bas de la jupe : cornes qui portent les butees, talon droit, boite plate a gauche. Contours en plan (Z, X), vus de dessous ; tout descend trop bas, un seul plan coupe le dessous a la fin."""
    yb = Y_BORD - .5; fond = lambda sg: [(0, sg * .6), (1.5, sg * 1.15), _corne(2.20, .195, sg)]
    # cornes : flanc interieur et face avant suivent l'index braque a 28 degres (vus de dessous sur la piece reelle), la butee les coiffe ; epaule ronde du cote exterieur [P]
    td = prisme(adouci([_corne(3.04, .195, -1), _corne(3.04, .675, -1), (1.2, -2.35), (.45, -2.38), (.10, -2.25), (-.2, -1.4)] + fond(-1), [.03, .14, .5, .2, .1, 0, 0, .1, 0]), PXZ, yb, 16.2, .0); dessus = plan((-2.4, 15.19, 2.2), (-.05, 1, .10))
    def talon(P): d = -.469 * (P[:, 2] + .148) + .883 * (np.abs(P[:, 0]) - .278); return _i2v(td(P), dessus(P), .12 + .24 * np.clip((d - .28) / .25, 0, 1))
    td_ = _pres(talon, (-2.5, yb, -.3), (0, 15.6, 2.7)); g = f; f = lambda P: _u2v(g(P), td_(P), .06 + .14 * np.clip((P[:, 2] - .45) / .5, 0, 1))
    # corne gauche et boite d'un seul bloc : le flanc file droit de la face avant jusqu'a l'arete arriere, qui descend jusqu'au bord [P] ; arete haute ronde sur la corne, vive sur la boite
    tg = prisme(adouci([_corne(3.04, .195), _corne(3.04, .675), (1.5, 2.49), (.75, 2.645), (-.66, 2.645), (-1.0, 1.75), (-.6, 1.2)] + fond(1), [.03, .14, .5, .6, .05, .1, 0, 0, .1, 0]), PXZ, yb, 17.10, .0)
    fg = prisme(adouci([(16.30, -1.4), (16.36, -.66), (16.46, -.24), (16.50, .38), (16.46, .85), (16.37, 1.05), (15.32, 1.04), (15.205, 1.60), (15.18, 3), (13.5, 3), (13.5, -1.4)], [0, .1, .4, .5, .15, .08, .20, .12, 0, 0, 0]), PYZ, 0, 3.2, .0)
    boite = lambda P: _i2v(tg(P), fg(P), .06 + .14 * np.clip((P[:, 2] - 1.12) / .3, 0, 1) * np.clip((15.7 - P[:, 1]) / .3, 0, 1))
    boite = _pres(boite, (0, yb, -1.1), (2.75, 16.55, 2.7)); f = union(f, union(boite, _bande(1), r=.36), r=.10)
    return lambda P: _i2v(f(P), Y_BORD - P[:, 1], .05 + .04 * np.clip((np.hypot(P[:, 0], P[:, 2]) - 2.42) / .12, 0, 1))


def _oreilles(f):
    """Joues de l'axe chrome, reunies au fut par de grands conges qui forment une selle sous l'axe [P] [C]."""
    # grande : bout rond, bords qui s'ecartent vers le fut, dessous releve vers l'exterieur ; face exterieure plate devant, puis pan coupe droit jusqu'au fut, a aretes nettes
    r = R_OREILLE_D; x0, x1 = X_OREILLE_D; c = [(YA + 1.16, ZA), (YA + 1.215, ZA - .42), (YA + 1.25, ZA - 1.11), (23.25, .89), (23.45, .56), (23.66, .33), (23.87, .17), (24.05, -.15), (24.1, -.8), (19.6, -.8), (19.5, .30), (19.8, .37), (20.12, .46), (20.36, .58), (20.55, .80), (20.63, 1.09), (YA - 1.23, ZA - 1.02), (YA - 1.17, ZA - .45), (YA - 1.12, ZA)]
    og = union(prisme(c, PYZ, x0, x1, .06), cylindre((x0, YA + .02, ZA), (x1, YA + .02, ZA), r, .06)); biais, bas = plan((x0, 0, 1.50), (-1, 0, -.53)), plan((-1.89, 19.80, .40), (-.815, -.51, -.27))

    def grande(P):
        Q = P.copy(); y = P[:, 1]; Q[:, 1] = y + .30 * (P[:, 0] - x0) * _s((YA - .2 - y) / .8)[0]; return fd._i2(fd._i2(og(Q), biais(P), .05), bas(P), .14)
    gd = _pres(grande, (x0, 19.0, -.8), (x1, 24.2, ZA + r), 1.3); g = f

    def h(P):
        x, y, z = P.T; q = .06 + .26 * np.clip((z - .25) / .6, 0, 1); return _u2v(g(P), gd(P), q + .78 * _s((x + 1.95) / .5)[0])
    # petite : flanc exterieur fondu dans le fut par un tres grand conge
    r = R_OREILLE_G; x0_, x1_ = X_OREILLE_G; y0, z0 = YA + .02, ZA - .10
    cg = [(y0 + r, z0), (YA + 1.02, ZA - .40), (YA + 1.10, ZA - .75), (YA + 1.2, ZA - 1.3), (YA + 1.2, .3), (YA - 1.1, .3), (YA - 1.08, ZA - 1.3), (YA - 1.0, ZA - .70), (YA - .925, ZA - .36), (y0 - r, z0)]
    pg = _pres(union(prisme(cg, PYZ, x0_, x1_, .07), cylindre((x0_, y0, z0), (x1_, y0, z0), r, .07)), (x0_, YA - 1.1, .3), (x1_, YA + 1.2, z0 + r), 1.3)
    return lambda P: _u2v(h(P), pg(P), .42 + .18 * _s((.85 - P[:, 0]) / .3)[0] + .43 * _s((P[:, 0] - 1.05) / .35)[0])


def _nervure(f):
    """Nervure du phare : joue usinee, coin haut rond, bas en demi-cercle autour du boulon ; elle sort d'une embase large d'un pouce, a rebord en U, qui se fond dans l'evasement de la jupe [C] [P]."""
    N = K.NERVURE_PHARE; zf = N["z"][1]; yb, zt = N["trous_y"][1], N["trous_z"]; q = zf - zt
    emb = inter(prisme([(1.2, -.56), (2.02, -.56), (2.13, -.48), (2.25, -.21), (2.25, .21), (2.13, .48), (2.02, .56), (1.2, .56)], PXZ, 15.0, 19.2, .04), prisme(adouci([(-.53, 15.80), (.53, 15.80), (.53, 18.50), (-.24, 18.50), (-.53, 18.20)], [.2, .2, .2, .1, .1]), I4, 1.0, 3.2, 0), r=.06)

    def embase(P): Q = P.copy(); Q[:, 2] -= .11 * _s((16.40 - P[:, 1]) / .55)[0]; return emb(Q)
    c = list(adouci([(18.60, 1.3), (18.56, 2.05), (18.47, zf), (yb, zf)], [0, 0, .30, 0])) + [(yb - q * math.sin(t), zt + q * math.cos(t)) for t in np.linspace(0, math.pi / 2, 7)[1:]]
    c += [(yb - q - .01 - .14 * (1 - math.cos(t)), 2.50 - .14 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 5)] + [(yb - q - .17, 1.3)]
    return union(union(f, _pres(embase, (-.56, 15.8, 1.2), (.56, 18.5, 2.4)), r=.10), _pres(prisme(c, PYZ, *N["x"], .03), (N["x"][0], 15.9, 1.3), (N["x"][1], 18.6, zf)), r=.05)


def _patte(f):
    """Dos du bas : patin et patte percee qui portent le bras a galet, puis bossage a face plate ou se visse la valve [C]."""
    dos = repere(O, (0, 0, -1), (-1, 0, 0)); f = union(f, _pres(prisme(rect(1.16, 2.50, .15, 0, 17.25), dos, 1.3, 2.08, .06), (-.58, 16, -2.08), (.58, 18.5, -1.3)), r=.10)
    y = K.BRAS_GALET_T[1][1]; z = K.BRAS_GALET_T[1][2]; q = .37; bas = [(y - q * math.sin(t), z - q * math.cos(t)) for t in np.linspace(0, math.pi / 2, 7)]
    c = list(adouci([(18.47, -1.3), (18.47, z - q), (y, z - q)], [0, .37, 0])) + bas[1:] + [(y - q, -1.3)]; b = [(-.43, 16.3), (-.42, 16.05), (-.29, 15.62)] + [(.28 * math.cos(t), 15.52 + .28 * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 9)] + [(.29, 15.62), (.42, 16.05), (.43, 16.3)]
    f = union(f, _pres(prisme(b, dos, 1.3, Z_VALVE, .09), (-.43, 15.2, -Z_VALVE), (.43, 16.3, -1.3)), r=.18)
    return union(f, _pres(prisme(c, PYZ, -.43, .43, .05), (-.43, 16.0, -2.95), (.43, 18.5, -1.3)), r=.09)


Z_VALVE = 2.54                                    # face du bossage de la valve, derriere la jambe [C]


''')
bloc("def champ_corps(perce=True):", "I4 = np.eye(4)\n", '''def champ_corps(perce=True):
    """Champ de distance de toute la fonderie ; perce=False : sans les alesages."""
    # bras : a droite tube et collet rond, a gauche tube plus petit et bout aplati a deux lobes [C]
    brd = union(capsule((0, Y0, Z0), (-4.9, Y0, Z0), 1.0), tourne([(4.45, 0), (4.45, .98), (4.80, 1.0), (4.96, K.R_TOURILLON), (K.X_TOURILLON - .04, K.R_TOURILLON), (K.X_TOURILLON, K.R_TOURILLON - .04), (K.X_TOURILLON, 0)], repere((0, Y0, Z0), (-1, 0, 0), UY)), r=.05)
    bout = inter(cylindre((5.15, Y0, Z0), (K.X_TOURILLON, Y0, Z0), 1.03, .04), pave(repere((5.4, Y0, Z0), UZ, UX), 3, 3, 1.60, .02), r=.16)
    brg = union(capsule((0, Y0, Z0), (5.0, Y0, Z0), .92, .84), bout, r=.45)
    ridge = capsule((0, 25.6, 1.30), (0, 27.1, 2.25), .42)
    f = union(union(brd, brg, r=.10), _ame, r=.32); f = union(f, ridge, r=.45); f = _au_fut(f, _fut)
    f = union(f, _bande(-1), r=.05)                                        # longeron droit ; le gauche vient avec la boite
    # bride triangulaire de l'amortisseur de shimmy
    cb = adouci([(z, x) for x, z in ((1.75, .55), (2.42, .55), (2.74, 1.05), (3.02, 1.27), (3.46, 1.36), (3.38, 1.90), (3.20, 2.22), (3.16, 2.66), (2.86, 2.90), (1.14, 2.50), (.93, 2.06), (1.12, 1.78), (1.6, 1.2))], [.05, .1, .2, .2, .16, .2, .2, .16, .16, .2, .16, .15, .05])
    f = union(f, prisme(cb, PXZ, 28.02, K.Y_SOMMET + .05, .05), r=.22)
    f = _patte(_jupe(_nervure(_oreilles(f))))
    # reliefs de fonderie : pave a numeros sous l'ame, pastille oblongue sur les bras, languette derriere la tete
    f = union(f, inter(prisme(rect(1.50, 1.20, .12, 0, 25.10), I4, 0, 2.4, .04), cylindre((0, 24, 0), (0, 26.5, 0), K.R_CORPS + .09, .02), r=.03), r=.04)
    f = union(f, inter(pave(repere((-1.10, 27.55, 2.6), UZ, UX), 1.62, .42, 1.0, .20), cylindre((-3, Y0, Z0), (1, Y0, Z0), 1.05, .02), r=.02), r=.03)
    f = union(f, inter(prisme(rect(.80, 1.4, .36, 0, 28.9), repere(O, (0, 0, -1), (-1, 0, 0)), 1.5, 3, .02), cylindre((0, 27, 0), (0, 29.10, 0), 2.16, .02), r=.03), r=.05)
    # sieges plats des boulons creux qui arretent les axes de tourillon, devant et derriere chaque bras
    for s, (av, ar) in SIEGES.items():
        f = union(f, cylindre((s * X_ARRET, Y_ARRET, ar), (s * X_ARRET, Y_ARRET, av), .47, .02), r=.10)
    f = inter(f, plan((0, K.Y_SOMMET, 0), UY))                             # dessus usine d'un seul plan
    if not perce:
        return f
    return moins(f, *percages(), r=.0)


''')
# boulon d'arret de l'axe : sur le nouveau bout de la petite oreille, presque dans l'axe de la jambe vers l'avant
r('''PHI_ARRET, X_AXE_ARRET = 10.0, .90 ''', '''PHI_ARRET, X_AXE_ARRET = 6.0, .92 ''')
r('''P_ARRET = (X_AXE_ARRET, YA + .905 * U_ARRET[1], ZA + .905 * U_ARRET[2])''', '''P_ARRET = (X_AXE_ARRET, YA + .02 + .825 * U_ARRET[1], ZA - .10 + .825 * U_ARRET[2])''')
r('''R_VIS, D_VIS = 2.86, .655 ''', '''R_VIS, D_VIS = 2.86, .585 ''')
# cordons cremes : coins des longerons a chaque hauteur
r('''    f = champ_corps(perce=False); T = sorted(set(round(float(v), 2) for v in list(np.arange(n) * 360 / n) + [s * a % 360 for s in (1, -1) for a in (76.5, 78.5, 80.5, 95.5, 97.4, 99.5)])); m = len(T);''',
  '''    coin = lambda k, q: math.degrees(math.atan2(1.86, np.interp(y, BANDE["y"], BANDE[k][q])))
    f = champ_corps(perce=False); T = sorted(set(round(float(v), 2) for v in list(np.arange(n) * 360 / n) + [s * (coin(k, q) + e) % 360 for s, k in ((1, "g"), (-1, "d")) for q in (0, 1) for e in (-2, 0, 2)])); m = len(T);''')
# axe chrome : tout ce qui touche la joue droite suit sa face
r('''q([(-3.20, 0), (-3.20, .87), (-3.12, .97), (-2.92, .97), (-2.92, 0)], 32, "mastic_creme")''', '''q([(x0 - .28, 0), (x0 - .28, .87), (x0 - .20, .97), (x0, .97), (x0, 0)], 32, "mastic_creme")''')
r('''q([(-3.284, 0), (-3.284, .64), (-3.18, .64), (-3.18, 0)], 24, "acier_sombre")''', '''q([(-3.284, 0), (-3.284, .64), (x0 - .26, .64), (x0 - .26, 0)], 24, "acier_sombre")''')
r('''    r = K.AXE_CHROME["r"]

    def q(P, n, fin, **k)''', '''    r = K.AXE_CHROME["r"]; x0 = X_OREILLE_D[0]

    def q(P, n, fin, **k)''')
r('''f = inter(f, plan((-1.66, 0, 0), (-1, 0, 0)))''', '''f = inter(f, plan((-1.63, 0, 0), (-1, 0, 0)))''')
# joint de la bouche elargie
r('''[(y + .075, 2.21), (y + .062, 2.09)''', '''[(y + .075, 2.27), (y + .062, 2.11)'''); r('''(y + .328, 1.91), (y + .328, 2.21)]''', '''(y + .328, 1.91), (y + .328, 2.27)]''')
# valve posee sur son bossage
r('''    x = -.10; M = repere((x, 15.60, 0), (0, 0, -1), UY); rg = "rouge_vif"''', '''    x, d0 = -.03, Z_VALVE - 2.35; M = repere((x, 15.55, -d0), (0, 0, -1), UY); rg = "rouge_vif"''')
r('''b = np.array([x, 15.36, -3.05])''', '''b = np.array([x, 15.31, -3.05 - d0])'''); r('''coude([(x, 15.60, -2.60), (x, 15.60, -2.88), tuple(b)], .13)''', '''coude([(x, 15.55, -2.60 - d0), (x, 15.55, -2.88 - d0), tuple(b)], .13)''')
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
