# -*- coding: utf-8 -*-
"""Oreilles en profil x contour en plan (voiles tangents au fut, plus de selle), goussets relus sur quatre vues recalees, longerons prolonges en dessous de gousset, cornes et boite separees,
embase de nervure fondue, tete (pave, pastille, cordons, boulons d'arret, encre) remise a la hauteur donnee par le faisceau a sept photos (t96.py)."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


def bloc(a, b, neuf):
    """Remplace tout ce qui va du repere a (compris) au repere b (non compris)."""
    global s
    assert s.count(a) == 1 and s.count(b) == 1, (s.count(a), s.count(b), a[:60], b[:60]); i, j = s.index(a), s.index(b); assert i < j; s = s[:i] + neuf + s[j:]


r("Y_BORD = K.Y_JUPE + .24                           # bord bas de la jupe : 1,19 au-dessus de l'axe haut du compas et 1,96 sous le boulon bas du phare, sur les trois photos [P]",
  "Y_BORD = K.Y_JUPE + .30                           # bord bas de la jupe : 1,90 sous le boulon bas du phare, sur la face du 960 recalee avec la fonderie [P] [C]")
r("(-103, 2.035, 2.37, 16.00, 15.25, .16), (-88, 2.02, 2.365, 16.00, 15.30, .16)", "(-103, 2.035, 2.35, 16.00, 15.25, .12), (-88, 2.02, 2.345, 16.00, 15.30, .12)")

# ---------------------------------------------------------------- longerons, jupe, oreilles, nervure
bloc("# longerons plats des deux flancs [C]", "def _patte(f):", '''# longerons plats des deux flancs [C], visibles aussi sur la photo officielle [P] : bords arriere et avant (Z) selon la hauteur
BANDE = dict(y=(13.4, 14.4, 15.3, 15.7, 16.4, 17.4, 18.3, 19.5, 21.0, 23.3, 24.0, 26.0),
             d=((.10, .06, -.02, -.05, -.10, -.13, -.15, -.17, -.27, -.33, -.335, -.335), (.66, .64, .59, .51, .42, .38, .38, .37, .29, .235, .225, .225)),
             g=((-.20, -.20, -.20, -.20, -.20, -.20, -.21, -.25, -.30, -.33, -.335, -.335), (.32, .32, .32, .32, .32, .32, .32, .30, .27, .235, .225, .225)))
# dessous des goussets, |X| selon la hauteur : il quitte le flanc par un grand arc et finit tangent au bras ; lu par A x F, A x R et B x R [C], a .1 pres sur le 960 [P]
GOUSSET = ((13.0, 23.45, 23.80, 24.06, 24.28, 24.47, 24.65, 24.85, 25.22, 25.67, 25.90, 26.16, 26.35, 26.46), (1.87, 1.87, 1.885, 1.935, 2.00, 2.09, 2.24, 2.46, 2.93, 3.50, 3.80, 4.20, 4.72, 5.40))


def _lisse(v, n=12, e=.06):
    """Filtre une courbe echantillonnee tous les .02 pouce."""
    g = np.exp(-(np.arange(-n, n + 1) * .02 / e) ** 2 / 2); return np.convolve(np.pad(v, n, mode="edge"), g / g.sum(), "valid")


def _bande(s):
    """Longeron d'un flanc : a droite il descend jusqu'au bord en suivant l'evasement ; a gauche il s'ouvre en trompette sur le dessus de la boite [P] ; en haut il devient le dessous du gousset."""
    Y = np.arange(13.4, 26.01, .02); ar, av = BANDE["d" if s < 0 else "g"]
    if s < 0: X = _rayon(np.stack([-np.ones(len(Y)), Y, 0 * Y], 1))[0]; X = (X + 1.87 + np.sqrt((X - 1.87) ** 2 + .0009)) / 2
    else: X = np.interp(Y, (16.1, 16.7, 16.92, 17.12, 17.32, 17.47, 17.62, 17.78), (2.10, 2.12, 2.11, 2.07, 2.02, 1.965, 1.92, 1.90))
    X = _lisse(np.maximum(X, np.interp(Y, *GOUSSET)) - .03 * _s((Y - 23.95) / .3)[0]); pente = np.gradient(X, .02)

    def f(P):
        y = P[:, 1]; x = s * P[:, 0]; a, b = np.interp(y, BANDE["y"], ar), np.interp(y, BANDE["y"], av)
        d = fd._i2((x - np.interp(y, Y, X)) / np.sqrt(1 + np.interp(y, Y, pente) ** 2), np.abs(P[:, 2] - (a + b) / 2) - (b - a) / 2, .05); d = fd._i2(d, 1.1 - x, .02); return fd._i2(d, y - 24.5 if s < 0 else np.maximum(y - 24.5, 16.0 - y), .02)
    return f


def _jupe(f):
    """Bas de la jupe : cornes qui portent les butees, boite plate a gauche. Contours en plan (Z, X), vus de dessous ; tout descend trop bas, un seul plan coupe le dessous a la fin."""
    yb = Y_BORD - .5

    def corne(sg, flanc, ray, s0, s1, y0, y1, dessus):
        """Le flanc interieur et la face avant suivent l'index braque a 28 degres, la butee les coiffe ; epaule ronde dehors ; le flanc exterieur, oblique au bord (pente s0), se redresse vers le haut (pente s1) [P]."""
        ct = prisme(adouci([_corne(3.04, .195, sg), _corne(3.04, .675, sg)] + flanc + [(0, sg * .6), (1.5, sg * 1.15), _corne(2.20, .195, sg)], [.03, .14] + ray + [0, .1, 0]), PXZ, yb, 16.2, .0)

        def g(P):
            Q = P.copy(); Q[:, 0] += sg * (s0 - s1) * np.clip((P[:, 1] - y0) / (y1 - y0), 0, 1) * np.clip(2.22 - P[:, 2], 0, 3)
            d = -.469 * (P[:, 2] + .148) + .883 * (np.abs(P[:, 0]) - .278); return _i2v(ct(Q), dessus(P), .12 + .17 * np.clip((d - .33) / .15, 0, 1))
        return g
    rc = lambda P: .06 + .24 * np.clip((P[:, 2] - .45) / .6, 0, 1)
    td = _pres(corne(-1, [(1.2, -2.342), (.05, -2.445), (0, -2.2), (-.2, -1.4)], [.5, .05, .1, 0], .09, .04, 14.6, 15.3, plan((-2.4, 15.26, 2.2), (-.05, 1, .10))), (-2.5, yb, -.3), (0, 15.7, 2.7))
    tg = _pres(corne(1, [(1.04, 2.577), (.7, 2.59), (.2, 1.2)], [.5, .1, 0], .235, .145, 14.8, 15.3, plan((2.2, 15.27, 2.2), (0, 1, .08))), (0, yb, .2), (2.7, 15.8, 2.7))
    # boite : face avant plate qui se fond dans la jupe, flanc droit jusqu'a l'arete arriere vive, dessus en dos d'ane [P] [C]
    pb = prisme(adouci([(1.04, 1.2), (1.04, 2.56), (.30, 2.60), (-.66, 2.60), (-1.0, 1.75), (-.6, 1.2)], [0, .07, .6, .05, .1, 0]), PXZ, yb, 17.2, .0)
    fb = prisme(adouci([(16.39, -1.4), (16.45, -.66), (16.55, -.24), (16.59, .38), (16.55, .85), (16.46, 1.06), (13.5, 1.06), (13.5, -1.4)], [0, .1, .4, .5, .15, .05, 0, 0]), PYZ, 0, 3.2, .0)
    boite = union(_pres(inter(pb, fb, r=.06), (0, yb, -1.1), (2.65, 16.65, 1.1)), _bande(1), r=.30); g = f

    def h(P):
        x, y, z = P.T; r = rc(P); d = _u2v(g(P), td(P), r); d = _u2v(d, boite(P), .10 + .42 * np.clip((z - .72) / .3, 0, 1)); d = _u2v(d, tg(P), r * (1 - .5 * np.clip((x - 2.1) / .25, 0, 1)))
        return _i2v(d, Y_BORD - y, .05 + .07 * np.clip((np.hypot(x, z) - 2.42) / .12, 0, 1))
    return h


def _voile(xj, sg, q):
    """Voile d'une oreille, en plan (Z, X) : arc concave de rayon q qui part droit de la joue interieure X = xj et finit tangent au fut."""
    cx = xj + sg * q; cz = math.sqrt((K.R_CORPS + q) ** 2 - cx * cx); a0, a1 = -sg * math.pi / 2, math.atan2(-cx, -cz); a1 = a1 if abs(a1 - a0) < math.pi else a1 - math.copysign(2 * math.pi, a1)
    return [(cz + q * math.cos(a), cx + q * math.sin(a)) for a in np.linspace(a0, a1, 11)]


def _saillie(C):
    """De combien un contour en plan (Z, X) depasse du fut, degre par degre : le conge au fut n'est jamais plus grand, sinon il gonfle la ou les deux surfaces se confondent."""
    C = np.array(C, float); D = np.roll(C, -1, axis=0); t = np.linspace(0, 1, 60)[:, None, None]; P = (C + (D - C) * t).reshape(-1, 2); a, R = np.degrees(np.arctan2(P[:, 1], P[:, 0])), np.hypot(*P.T); S = np.zeros(361)
    for i in range(361): m = np.abs(a - (i - 180)) < 1.0; S[i] = max(R[m].max() - K.R_CORPS, 0) if m.any() else 0
    return S


def _oreilles(f):
    """Joues de l'axe chrome : profil vu de cote x contour vu de dessus ; entre elles, chaque joue rejoint le fut par un grand voile tangent, que les alesages entament [P] [C]."""
    # grande : bout rond, bords qui s'ecartent vers le fut et vers l'interieur ; face exterieure plate devant, puis pan coupe droit jusqu'au fut ; dessous arriere en rampe vers le flanc
    r = R_OREILLE_D; x0, x1 = X_OREILLE_D
    c = [(YA + 1.16, ZA), (YA + 1.215, ZA - .42), (YA + 1.25, ZA - 1.11), (23.25, .89), (23.45, .56), (23.66, .33), (23.87, .17), (24.05, -.15), (24.1, -.8), (19.6, -.8), (19.5, .33), (19.7, .39), (20.0, .41), (20.18, .47), (20.33, .58), (20.45, .72), (20.53, .87), (20.57, 1.05), (YA - 1.23, ZA - 1.02), (YA - 1.17, ZA - .45), (YA - 1.12, ZA)]
    pf = union(prisme(c, PYZ, x0 - .3, .3, 0), cylindre((x0 - .3, YA + .02, ZA), (.3, YA + .02, ZA), r, 0)); ct = [(3.9, x0), (3.9, x1)] + _voile(x1, 1, 1.0) + [(1.2, -.30), (-.8, -.30), (-.8, x0)]; pl = prisme(ct, PXZ, 18.5, 24.6, 0)
    biais, rampe, sd = plan((x0, 0, 1.50), (-1, 0, -.53)), plan((-2.165, 20.22, .34), (-1, -.33, -.45)), _saillie(ct)

    def grande(P):
        x, y, z = P.T; Q = P.copy(); Q[:, 1] = YA + (y - YA) / (1 + .065 * np.clip(x - x0, 0, 2.5)); a = .06 + np.clip((x + 1.62) / .35, 0, 1) * np.where(y < YA, .19, .09)
        return fd._i2(fd._i2(_i2v(pf(Q), pl(P), a), biais(P), .05), rampe(P), .10)
    # petite : flanc exterieur fondu dans le fut par un tres grand arc
    r_ = R_OREILLE_G; x0_, x1_ = X_OREILLE_G; y0, z0 = YA + .02, ZA - .10
    cg = [(y0 + r_, z0), (YA + 1.02, ZA - .40), (YA + 1.10, ZA - .75), (YA + 1.2, ZA - 1.3), (YA + 1.2, .3), (YA - 1.1, .3), (YA - 1.08, ZA - 1.3), (YA - 1.0, ZA - .70), (YA - .925, ZA - .36), (y0 - r_, z0)]
    qf = union(prisme(cg, PYZ, -.4, 2.4, 0), cylindre((-.4, y0, z0), (2.4, y0, z0), r_, 0)); cu = [(3.7, x0_), (3.7, x1_)] + [(1.75 - 2.67 * math.sin(t), x1_ + 2.67 * (1 - math.cos(t))) for t in np.linspace(0, .596, 7)] + [(.25, 1.2), (1.0, -.15)] + _voile(x0_, -1, .75)[::-1]
    ql = prisme(cu, PXZ, 20.0, 24.0, 0); sg = _saillie(cu)
    def petite(P): return _i2v(qf(P), ql(P), .07 + np.clip((.55 - P[:, 0]) / .3, 0, 1) * np.where(P[:, 1] < YA, .13, .06))
    gd = _pres(grande, (x0, 19.0, -.8), (-.3, 24.2, ZA + r), 1.3); pg = _pres(petite, (-.2, YA - 1.1, .25), (1.95, YA + 1.2, z0 + r_), 1.3); g = f

    def h(P):
        x, y, z = P.T; t = np.degrees(np.arctan2(x, z)); v = np.clip((x + 1.75) / .3, 0, 1); dedans = np.where(y < YA, .45, .30)
        a = np.minimum((.06 + .28 * np.clip((z - .25) / .6, 0, 1)) * (1 - v) + dedans * v, np.maximum(1.4 * np.interp(t, _ANGLES, sd), .003)); b = np.minimum(dedans, np.maximum(1.4 * np.interp(t, _ANGLES, sg), .003))
        return _u2v(_u2v(g(P), gd(P), a), pg(P), b)
    return h


def _nervure(f):
    """Nervure du phare : joue usinee, coin haut rond, bas en demi-cercle autour du boulon, prolongee en une cote plus basse ; elle sort d'une embase large d'un pouce, a rebord en U, qui se fond dans la jupe [C] [P]."""
    N = K.NERVURE_PHARE; zf = N["z"][1]; yb, zt = N["trous_y"][1], N["trous_z"]; q = zf - zt
    emb = inter(prisme([(1.2, -.56), (2.02, -.56), (2.13, -.48), (2.25, -.21), (2.25, .21), (2.13, .48), (2.02, .56), (1.2, .56)], PXZ, 15.0, 19.2, .04), prisme(adouci([(-.53, 15.74), (.53, 15.74), (.53, 18.50), (-.24, 18.50), (-.53, 18.20)], [.2, .2, .2, .1, .1]), I4, 1.0, 3.2, 0), r=.06)

    def embase(P): Q = P.copy(); Q[:, 2] -= .11 * _s((16.40 - P[:, 1]) / .55)[0]; return emb(Q)
    c = list(adouci([(18.60, 1.3), (18.56, 2.05), (18.47, zf), (yb, zf)], [0, 0, .30, 0])) + [(yb - q * math.sin(t), zt + q * math.cos(t)) for t in np.linspace(0, math.pi / 2, 7)[1:]]
    c += [(yb - q - .01 - .10 * (1 - math.cos(t)), 2.55 - .10 * math.sin(t)) for t in np.linspace(0, math.pi / 2, 5)] + [(15.80, 2.44), (15.72, 2.39), (15.70, 1.3)]
    e, n = _pres(embase, (-.56, 15.7, 1.2), (.56, 18.5, 2.4)), _pres(prisme(c, PYZ, *N["x"], .03), (N["x"][0], 15.7, 1.3), (N["x"][1], 18.6, zf))

    def h(P): b = np.clip((16.05 - P[:, 1]) / .25, 0, 1); return _u2v(_u2v(f(P), e(P), .10 + .25 * b), n(P), .05 + .10 * b)
    return h


''')

# ---------------------------------------------------------------- goussets
bloc("def _ame(P):", "def champ_corps(perce=True):", '''_YG = np.arange(20.0, 28.01, .02)
_XG = _lisse(np.interp(_YG, *GOUSSET) - .03 * (1 - _s((_YG - 23.6) / .3)[0])); _PG = np.gradient(_XG, .02)                                     # dessous : |X| et sa pente ; sous 23,6 le longeron prend le relais
_FG = _lisse(np.interp(_YG, (20, 24.0, 24.30, 24.50, 24.65, 24.80, 25.0, 28.0), (.225, .225, .205, .215, .26, .375, .56, 3.41))); _QG = np.gradient(_FG, .02)      # bord avant (Z) et sa pente
_AG = np.interp(_YG, (20, 24.0, 24.2, 24.6, 28), (-.335, -.335, -.36, -.8, -.8))                                                               # bord arriere du longeron


def _ame(P):
    """Goussets entre les bras et le fut, symetriques : peau avant inclinee, dessous plat qui prolonge le longeron du flanc, rebord haut, poche concave derriere."""
    Q = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1); x, y, z = Q.T; yi = lambda T: np.interp(y, _YG, T)
    haut = y - (Y0 + .92); bas = (x - yi(_XG)) / np.sqrt(1 + yi(_PG) ** 2); avant = fd._i2((z - yi(_FG)) / np.sqrt(1 + yi(_QG) ** 2), z - (Z0 + .62), .5)
    m = np.clip(.80 + .30 * (y - 25.0) / 3.2, .78, 1.12); arr = fd._i2((m * (x - 2.2) - .38 + .25 * np.clip((26.15 - y) / 1.25, 0, 1) - z) / np.hypot(1, m), yi(_AG) - z, .05)
    n = np.array([.16, .33, -.93]); n /= np.linalg.norm(n); fond = -((Q - np.array([3.55, 27.9, .62])) @ n)      # poche creusee contre le fut : fond presque plat, le plus profond pres du fut
    poche = fd._i2(fond, y - 27.95 - .05 * (3.3 - x), .14)
    d = fd._i2(fd._i2(haut, bas, .07), avant, .10); d = fd._i2(d, arr, .07); return fd._i2(fd._i2(d, -poche, .07), 23.2 - y, .02)


def _au_fut(f, g):
    """Raccord des bras et des goussets au fut : grand conge devant, petit derriere (la poche garde sa paroi nette le long du fut), aucun la ou le gousset se confond avec le flanc."""
    def h(P): return _u2v(f(P), g(P), (.12 + .28 * np.clip((P[:, 2] + .15) / .7, 0, 1)) * np.clip((P[:, 1] - 24.1) / .6, .1, 1))
    return h


''')

# ---------------------------------------------------------------- reliefs de la tete, quincaillerie, marquages
r("prisme(rect(1.50, 1.20, .12, 0, 25.10), I4, 0, 2.4, .04), cylindre((0, 24, 0), (0, 26.5, 0)", "prisme(rect(1.40, .95, .12, 0, 24.46), I4, 0, 2.4, .04), cylindre((0, 23.5, 0), (0, 25.5, 0)")
r("pave(repere((-1.10, 27.55, 2.6), UZ, UX), 1.62, .42, 1.0, .20)", "pave(repere((-1.36, 27.50, 2.6), UZ, UX), 1.72, .45, 1.0, .20)")
r("X_ARRET, Y_ARRET = 3.78, 27.62 ", "X_ARRET, Y_ARRET = 3.76, 27.44 ")
r("Y_BUTEE = (14.45, 15.05); R_VIS, D_VIS = 2.86, .585", "Y_BUTEE = (14.53, 15.13); R_VIS, D_VIS = 2.83, .585")
r('relief("21268 000 00", 1.30, .145, pave_(-.62, 25.22)) + relief("342", .33, .135, pave_(.29, 24.56))', 'relief("21268 000 00", 1.20, .14, pave_(-.56, 24.58)) + relief("342", .33, .135, pave_(.27, 24.01))')
r("oblong(-1.71, 27.565)", "oblong(-2.02, 27.515)"); r("oblong(-1.71, 27.435)", "oblong(-2.02, 27.385)")
r("bague_creme(24.25, .30, .4, creux=(302, -.12, 26)) + bague_creme(19.45, .29, 2.1)", "bague_creme(23.75, .36, .4, creux=(300, -.08, 20)) + bague_creme(19.20, .31, 2.1)")
r("(.03, .12), (.03, .25), (.15, .25), (.19, .21), (.19, .115), (.12, .10), (.12, 0)], 18, n, fins=[n] * 6", "(.03, .12), (.03, .25), (.26, .25), (.30, .21), (.30, .115), (.21, .10), (.21, 0)], 18, n, fins=[n] * 6")
r("((.044, .15, .024, .050, 9), (.090, .175, .012, .015, 4), (.078, .10, .010, .010, 4), (.112, .13, .009, .012, 4), (.070, .225, .010, .008, 4))", "((.036, .010, .022, .048, 9), (.066, -.004, .012, .015, 4), (.048, -.055, .010, .012, 4), (.086, -.015, .008, .011, 4), (.020, .078, .009, .010, 4))")
r("((.042, .28, .020, .055, 9), (.085, .33, .012, .010, 4), (.098, .295, .009, .009, 4))", "((.026, .015, .018, .050, 9), (.060, -.010, .013, .012, 4), (.082, .045, .009, .010, 4))")
r("PLAQUE_H = dict(y=26.42,", "PLAQUE_H = dict(y=26.28,")
r("o=K.t(2.20, 26.17, 1.416), n=K.dt(0, -.677, .736), x=K.dt(1, 0, 0), l=1.24", "o=K.t(2.51, 26.31, 1.80), n=K.dt(0, -.689, .725), x=K.dt(1, 0, 0), l=1.24")
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
