# -*- coding: utf-8 -*-
"""Bras de tourillon refaits sur les vues de dessus, de dos et de bout (t104 a t112) : bout gauche a deux levres, tablette plate du dessus, poche ouverte vers le haut dont le fond entame l'arriere du tube,
bossages des boulons d'arret ; bride de l'amortisseur prolongee jusque dans le bras ; voiles des oreilles prolonges sous la surface du fut (plus de facettes fendues au point de tangence) et mieux arrondis."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


def bloc(a, b, neuf):
    """Remplace tout ce qui va du repere a (compris) au repere b (non compris)."""
    global s
    assert s.count(a) == 1 and s.count(b) == 1, (s.count(a), s.count(b), a[:60], b[:60]); i, j = s.index(a), s.index(b); assert i < j; s = s[:i] + neuf + s[j:]


# ---------------------------------------------------------------- voiles des oreilles
r("    return [(cz + q * math.cos(a), cx + q * math.sin(a)) for a in np.linspace(a0, a1, 11)]\n",
  "    e = math.atan2(cx + q * math.sin(a1), cz + q * math.cos(a1))      # au-dela de la tangence le contour s'enfonce doucement : un coin a fleur du fut fendrait le maillage\n"
  "    return [(cz + q * math.cos(a), cx + q * math.sin(a)) for a in np.linspace(a0, a1, 11)] + [(p * math.cos(e + sg * w), p * math.sin(e + sg * w)) for p, w in ((1.795, .11), (1.70, .25))]\n")
r("a = .06 + np.clip((x + 1.62) / .35, 0, 1) * np.where(y < YA, .19, .09)", "a = .06 + .36 * np.clip((x + 1.58) / .8, 0, 1)")
r(".07 + np.clip((.55 - P[:, 0]) / .3, 0, 1) * np.where(P[:, 1] < YA, .13, .06)", ".07 + .28 * np.clip((.52 - P[:, 0]) / .5, 0, 1)")
r("P_ARRET = (X_AXE_ARRET, YA + .02 + .825 * U_ARRET[1], ZA - .10 + .825 * U_ARRET[2])", "P_ARRET = (X_AXE_ARRET, YA + .02 + .79 * U_ARRET[1], ZA - .10 + .79 * U_ARRET[2])")
r("[cylindre(P_ARRET, _le_long(P_ARRET, U_ARRET, .5), .32, 0)]", "[cylindre(P_ARRET, _le_long(P_ARRET, U_ARRET, .5), .35, 0)]")
r("p = rond(-.012, .042, .285, 18, n)", "p = rond(-.012, .042, .31, 18, n)")
r("(.03, .12), (.03, .25), (.26, .25), (.30, .21), (.30, .115)", "(.03, .12), (.03, .28), (.26, .28), (.30, .24), (.30, .115)")

# ---------------------------------------------------------------- bras
bloc("_YG = np.arange(20.0, 28.01, .02)", "def champ_corps(perce=True):", '''_YG = np.arange(20.0, 28.61, .02)
_XG = _lisse(np.interp(_YG, *GOUSSET) - .03 * (1 - _s((_YG - 23.6) / .3)[0])); _PG = np.gradient(_XG, .02)                                     # dessous : |X| et sa pente ; sous 23,6 le longeron prend le relais
_FG = _lisse(np.interp(_YG, (20, 24.0, 24.30, 24.50, 24.65, 24.80, 25.0, 28.6), (.225, .225, .205, .215, .26, .375, .56, 3.98))); _QG = np.gradient(_FG, .02)      # bord avant (Z) et sa pente
_AG = np.interp(_YG, (20, 24.0, 24.2, 24.6, 28.6), (-.335, -.335, -.36, -.8, -.8))                                                             # bord arriere du longeron
_FOND = {s: _lisse(np.minimum(a + .287 * (_YG - 27.88), _FG - .36), 20, .16) for s, a in ((-1, 1.23), (1, 1.03))}                              # fond de la poche (Z) : presque droit, puis parallele a la peau avant vers le bas
_PF = {s: np.gradient(v, .02) for s, v in _FOND.items()}
# dessus des bras [C] : hauteur sur l'axe, normale (Y, Z) et distance du pan avant tangent au tube, dessous, bord arriere vu de dessus (|X|, Z) : il contourne la poche et meurt le long du col
TABLETTE = {-1: (1.07, (.724, .690), 1.0, 27.80, ((2.03, .16), (2.12, .43), (2.17, .67), (2.22, 1.01), (2.37, 1.24), (2.65, 1.40), (3.0, 1.48), (3.85, 1.57), (5.1, 1.66))),
            1: (.94, (.810, .586), .81, 27.96, ((1.98, -.12), (2.20, .31), (2.41, .66), (2.69, .97), (2.95, 1.14), (3.32, 1.24), (3.7, 1.32), (4.2, 1.48), (5.1, 1.55)))}
# face de bout du bras gauche [C] : rayon selon l'angle (0 en haut, + vers l'avant) : disque a deux levres, l'une en haut, l'autre en bas vers l'arriere, dans le prolongement du gousset
BOUT_G = ((-176, -172, -166, -160, -155, -151, -146, -136, -126, -116, -106, -97, -85, -72, -61, -51, -42, -32, -23, -16, -11, -7, -3, 0, 6, 12, 17, 26, 39, 50, 63, 76, 88, 102, 114, 127, 139, 147, 156, 163, 172, 179),
          (.93, .99, 1.03, 1.04, 1.02, .97, .90, .84, .84, .86, .87, .88, .88, .89, .92, .94, .95, .95, .97, 1.01, 1.06, 1.06, 1.06, 1.05, 1.03, .97, .94, .93, .92, .91, .89, .87, .86, .85, .85, .86, .86, .85, .86, .87, .86, .89))


def _tour(T, e=3.0):
    """Table (angles, valeurs) sur une grille d'un degre, periodique et lissee."""
    g = np.arange(-12.0, 13.0); w = np.exp(-(g / e) ** 2 / 2); return np.convolve(np.interp(np.arange(-192.0, 193.0), T[0], T[1], period=360), w / w.sum(), "valid")


_RB = _tour(BOUT_G); _DB = np.degrees(np.gradient(_RB)) / _RB


def _bout_gauche(P):
    """Bout du bras gauche : la section a deux levres grandit doucement jusqu'a la face usinee."""
    x, y, z = P.T; y, z = y - Y0, z - Z0; t = np.degrees(np.arctan2(z, y)); k = .98 * (.91 + .09 * _s((x - 4.65) / .85)[0])
    return fd._i2(fd._i2((np.hypot(y, z) - k * np.interp(t, _ANGLES, _RB)) / np.sqrt(1 + np.interp(t, _ANGLES, _DB) ** 2), x - K.X_TOURILLON, .04), 2.0 - x, .02)


def _dessous(x, y): return (x - np.interp(y, _YG, _XG)) / np.sqrt(1 + np.interp(y, _YG, _PG) ** 2)


def _coin(P):
    """Pan avant de la tablette, tangent au tube de chaque bras."""
    d = {s: (P[:, 1] - Y0) * T[1][0] + (P[:, 2] - Z0) * T[1][1] - T[2] for s, T in TABLETTE.items()}; return np.where(P[:, 0] > 0, d[1], d[-1])


def _ame(P):
    """Goussets entre les bras et le fut, symetriques : peau avant inclinee, dessous plat qui prolonge le longeron du flanc, face arriere oblique le long du bord."""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; yi = lambda T: np.interp(y, _YG, T)
    avant = fd._i2((z - yi(_FG)) / np.sqrt(1 + yi(_QG) ** 2), fd._i2(z - (Z0 + .62), _coin(P), .10), .5)
    m = np.clip(.80 + .30 * (y - 25.0) / 3.2, .78, 1.12); arr = fd._i2((m * (x - 2.2) - .38 + .25 * np.clip((26.15 - y) / 1.25, 0, 1) - z) / np.hypot(1, m), yi(_AG) - z, .05)
    d = fd._i2(fd._i2(y - (Y0 + .80), _dessous(x, y), .07), avant, .10); return fd._i2(fd._i2(d, arr, .10), 23.2 - y, .02)


def _poche(P):
    """Creux ouvert vers l'arriere entre le col, le gousset et le bout du bras : fond presque droit qui entame l'arriere du tube, limite dehors par un pan oblique, en bas par le rebord du gousset [C]."""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; g = P[:, 0] > 0; F, p = (np.where(g, np.interp(y, _YG, T[1]), np.interp(y, _YG, T[-1])) for T in (_FOND, _PF))
    return fd._i2(fd._i2((z - F) / np.sqrt(1 + p * p), (x - 3.70 - .64 * (z - 1.33)) / 1.19, .35), _dessous(x, y) + .25, .25)


def _tablette(s):
    h, n, d, bas, C = TABLETTE[s]; c = adouci([(z, s * x) for x, z in C] + [(2.4, s * 5.1), (2.4, s * 1.2), (C[0][1] - .1, s * 1.2)], [0] + [9] * (len(C) - 2) + [0] * 4)
    return inter(_pres(prisme(c, PXZ, bas, Y0 + h, .10), (min(s * 1.2, s * 5.1), bas, -.3), (max(s * 1.2, s * 5.1), Y0 + h, 2.4)), plan((0, Y0 + n[0] * d, Z0 + n[1] * d), (0, *n)), r=.10)


def _bride(f):
    """Bride triangulaire de l'amortisseur de shimmy : un bossage plein dont la face avant descend se fondre dans le bras, sans dessous visible [C]."""
    cb = adouci([(z, x) for x, z in ((1.75, .66), (2.42, .66), (2.74, 1.10), (3.02, 1.29), (3.46, 1.37), (3.38, 1.90), (3.20, 2.22), (3.16, 2.66), (2.86, 2.90), (1.14, 2.50), (.93, 2.06), (1.12, 1.78), (1.6, 1.2))], [.05, .1, .3, .3, .10, .2, .2, .16, .16, .2, .16, .15, .05])
    b = _pres(inter(prisme(cb, PXZ, 26.9, K.Y_SOMMET + .05, .05), plan((2.86, K.Y_SOMMET, 2.90), (-.2265, -.144, .974)), plan((0, 27.95, 1.05), (0, -1, -.8)), r=.05), (.9, 26.9, .6), (3.5, K.Y_SOMMET, 2.95))
    return lambda P: _u2v(f(P), b(P), .05 + .13 * np.clip((P[:, 1] - 27.5) / .7, 0, 1))


def _au_fut(f, g):
    """Raccord des bras et des goussets au fut : grand conge devant comme derriere, aucun la ou le gousset se confond avec le flanc."""
    def h(P): return _u2v(f(P), g(P), .42 * np.clip((P[:, 1] - 24.1) / .6, .1, 1))
    return h


''')
bloc("    # bras : a droite tube et collet rond", "    f = _patte(_jupe(_nervure(_oreilles(f))))\n", '''    # bras : a droite tube et collet rond, a gauche tube plus petit et bout a deux levres ; tablette plate dessus [C]
    brd = union(capsule((0, Y0, Z0), (-4.9, Y0, Z0), 1.0), tourne([(4.45, 0), (4.45, .98)] + galbe(4.70, 1.0, 4.98, K.R_TOURILLON, 5) + [(K.X_TOURILLON - .04, K.R_TOURILLON), (K.X_TOURILLON, K.R_TOURILLON - .04), (K.X_TOURILLON, 0)], repere((0, Y0, Z0), (-1, 0, 0), UY)), r=.05)
    brg = union(capsule((0, Y0, Z0), (4.6, Y0, Z0), .90, .78), _bout_gauche, r=.12)
    f = union(union(brd, brg, r=.10), _ame, r=.32); f = union(f, capsule((0, 25.6, 1.30), (0, 27.1, 2.25), .42), r=.45); f = moins(f, _poche, r=.14)
    # sieges des boulons creux qui arretent les axes de tourillon, devant et derriere chaque bras : vrais bossages a gauche, a peine en relief a droite
    for s, (av, ar) in SIEGES.items(): f = union(f, cylindre((s * X_ARRET, Y_ARRET, Z0), (s * X_ARRET, Y_ARRET, av), .52 if s > 0 else .43, .02, .355 if s > 0 else .43), cylindre((s * X_ARRET, Y_ARRET, Z0), (s * X_ARRET, Y_ARRET, ar), .52 if s > 0 else .44, .02, .42), r=.10)
    f = _bride(union(f, _tablette(-1), _tablette(1), r=.07)); f = _au_fut(f, _fut)
    f = union(f, _bande(-1), r=.05)                                        # longeron droit ; le gauche vient avec la boite
''')
bloc("    # sieges plats des boulons creux qui arretent les axes de tourillon, devant et derriere chaque bras\n", "    f = inter(f, plan((0, K.Y_SOMMET, 0), UY)) ", "")
r("SIEGES = {-1: (2.64, .86), 1: (2.48, 1.02)}       # Z des sieges avant et arriere, par cote", "SIEGES = {-1: (2.78, .70), 1: (2.85, .77)}        # Z des sieges avant et arriere, par cote")
r("        av, ar = SIEGES[s]\n        L += [cylindre((s * 3.25", "        L += [cylindre((s * 3.25")
r("        L += [cylindre((s * X_ARRET, Y_ARRET, av), (s * X_ARRET, Y_ARRET, 4.0), .47, 0), cylindre((s * X_ARRET, Y_ARRET, ar), (s * X_ARRET, Y_ARRET, -1.0), .47, 0)]\n", "")

# ---------------------------------------------------------------- quincaillerie des tourillons
r("bavure(repere((X_ARRET, Y_ARRET, SIEGES[1][0]), UZ, UY), .24, .40, .09, 2.2, a=.05)", "bavure(repere((X_ARRET, Y_ARRET, SIEGES[1][0]), UZ, UY), .24, .335, .05, 2.2, a=.04)")
r("bavure(repere((s * X_ARRET, Y_ARRET, SIEGES[s][1]), (0, 0, -1), UY), .24, .41, .09, 1.1 + s, a=.12)", "bavure(repere((s * X_ARRET, Y_ARRET, SIEGES[s][1]), (0, 0, -1), UY), .24, .40, .08, 1.1 + s, a=.12)")
r('p = p + revolution([(5.962, .56), (5.962, .925), (6.075, .925), (6.10, .90), (6.10, .56)], 28, "bronze", ferme=True).T(M)', 're = .925 if s < 0 else .80; p = p + revolution([(5.962, .56), (5.962, re), (6.075, re), (6.10, re - .025), (6.10, .56)], 28, "bronze", ferme=True).T(M)')
r("revz([(av - .01, .175), (av - .01, .40), (av + .05, .395), (av + .05, .175)]", "revz([(av - .01, .175), (av - .01, .385), (av + .08, .38), (av + .08, .175)]")
r("h = .15 if s > 0 else .075 ", "h = .07 if s > 0 else .10 ")
r("(ar - .15, .155), (ar - .15, .245), (ar - .12, .275)", "(ar - .13, .155), (ar - .13, .245), (ar - .10, .275)")
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
