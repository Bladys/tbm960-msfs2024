# -*- coding: utf-8 -*-
"""Arriere des bras refait d'apres T x R, T x A, T x B, R (t113 a t118) : dessus en plateau mince dont le bord arriere file droit de l'arriere du bras au col, tangent ; dessous, un renfoncement
entre le fut, la peau arriere du gousset (verticale puis inclinee) et le plafond ; renfoncement gauche entaille dans le fut par une arete vive. Col arrondi en haut, evasement efface par endroits, languette qui epouse le col.
maj33.py <sortie> : part toujours de pieces_v27.py (= maj32)."""
import io, sys
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/pieces_v27.py"; S = sys.argv[1]; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


def bloc(a, b, neuf):
    """Remplace tout ce qui va du repere a (compris) au repere b (non compris)."""
    global s
    assert s.count(a) == 1 and s.count(b) == 1, (s.count(a), s.count(b), a[:60], b[:60]); i, j = s.index(a), s.index(b); assert i < j; s = s[:i] + neuf + s[j:]


# ---------------------------------------------------------------- fut et col
r("    x, y, z = P.T; v, dv = _s((y - 27.0) / 1.15); R = K.R_CORPS + .25 * v; D = .25 * dv / 1.15; m = y < 18.1\n",
  "    x, y, z = P.T; v, dv = _s((y - 27.0) / 1.15); c = _evase(x, y, z); R = K.R_CORPS + E_COL * v * c; D = E_COL * dv * c / 1.15; m = y < 18.1\n")
r("def _rayon(P):\n", '''# evasement du col selon l'angle (0 devant, 180 derriere), part de E_COL : (angle, sous le plateau droit, au-dessus, sous le plateau gauche, au-dessus) ; il s'efface sur les flancs des renfoncements
# et au droit du bord arriere des plateaux, qui file tangent a l'anneau usine [C]
E_COL = .20
COL = ((0, 1, 1, 1, 1), (60, 1, 1, 1, 1), (74, 0, 1, 0, 1), (98, 0, .9, 0, .9), (112, 0, .6, 0, .7), (122, .05, .40, .15, .60), (131, .25, .36, .55, .60), (142, .68, .70, .66, .68), (153, .88, .88, .80, .80), (165, 1, 1, .95, .95), (180, 1, 1, 1, 1))


def _tables_col():
    T = np.array(COL, float); g = np.arange(-12.0, 13.0); w = np.exp(-(g / 4.0) ** 2 / 2); w /= w.sum(); a = np.abs(np.arange(-12.0, 193.0)); a = np.where(a > 180, 360 - a, a); return [np.convolve(np.interp(a, T[:, 0], c), w, "valid") for c in T.T[1:]]


_COL = _tables_col()


def _evase(x, y, z):
    a = np.degrees(np.arctan2(np.abs(x), z)); i = np.arange(181.0); db, dh, gb, gh = (np.interp(a, i, c) for c in _COL); h = _s((y - 27.95) / .3)[0]; return np.where(x < 0, db + (dh - db) * h, gb + (gh - gb) * h)


def _rayon(P):
''')
r("    return fd._i2(fd._i2(d, Y_BORD - .5 - y, .05), y - K.Y_SOMMET - .07, .24)\n", "    return fd._i2(fd._i2(d, Y_BORD - .5 - y, .05), y - K.Y_SOMMET - .01, .41)\n")

# ---------------------------------------------------------------- bras
bloc("_AG = np.interp(_YG", "# dessus des bras [C]", '''_FA = _lisse(np.clip(-.10 + .87 * (_YG - 25.2), -.36, .74), 24, .20); _QA = np.gradient(_FA, .02)                                          # peau arriere (Z) : inclinee comme la peau avant, puis verticale, tangente au bras
_RA = .05 + .52 * _s((_YG - 24.35) / .7)[0] * (1 - _s((_YG - 26.3) / .5)[0])                                                                # grand arrondi entre le dessous et la peau arriere, plus serre en bas et en haut
# plateaux : bord arriere en plan (Z a |X| = 3,11 et pente), niveau, bas de la tranche, pente du plafond vers l'avant
PLATEAU = {-1: (.675, 1.15, Y0 + .985, 28.02, .38), 1: (.53, 1.12, Y0 + .865, 27.90, .55)}
''')
r("dessous, bord arriere vu de dessus (|X|, Z) : il contourne la poche et meurt le long du col", "dessous, bord arriere vu de dessus (|X|, Z) : une marche douce de .08 au-dessus du plateau, qui meurt le long du col")
bloc("def _ame(P):", "def _tablette(s):", '''def _ame(P):
    """Gousset d'un bras : peau avant inclinee, dessous plat qui prolonge le longeron du flanc, peau arriere ; le plateau le coiffe et deborde vers l'arriere jusqu'a un bord droit tangent au col [C]."""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; g = P[:, 0] > 0; yi = lambda T: np.interp(y, _YG, T); ze, pe, ni, pl, kp = (np.where(g, a, b) for a, b in zip(PLATEAU[1], PLATEAU[-1])); n = np.sqrt(1 + pe * pe)
    avant = fd._i2((z - yi(_FG)) / np.sqrt(1 + yi(_QG) ** 2), fd._i2(z - (Z0 + .62), _coin(P), .10), .5); bord = ze + pe * (x - 3.11)
    # la peau arriere, plane pres du fut, s'efface vers l'exterieur dans l'arriere du tube ; au-dessus de l'axe elle ne depasse pas le bord du plateau
    rt = np.where(g, .81, 1.0); t = np.abs(y - Y0) / rt; tube = Z0 - rt * np.where(t < .85, np.sqrt(np.clip(1 - t * t, .2, 1)), np.maximum(.527 - 1.6 * (t - .85), 0)); w = _s((x - 3.4) / 1.5)[0]
    v = _s((y - 27.15) / .45)[0]; fa = yi(_FA); A, B = w * (np.maximum(tube - fa, 0) + .06), v * np.maximum(np.minimum(bord + .05, tube + .02) - fa, 0); arr = (fa + (A + B + np.sqrt((A - B) ** 2 + .0036) - .06) / 2 - z) / np.sqrt(1 + yi(_QA) ** 2 + w * w + 1.4 * v * v * (x > 3.0))
    d = fd._i2(fd._i2(y - ni + .10, _dessous(x, y), .07), avant, .10); d = fd._i2(fd._i2(d, x - 4.9, .05), 23.2 - y, .02); d = _i2v(d, arr, yi(_RA))
    e = np.where(x + pe * z > 0, (bord - z) / n, np.hypot(x, z) - (3.11 * pe - ze) / n)                                                     # le bord droit, puis le cercle qui le touche
    b = fd._i2(fd._i2(e, y - ni, .11), fd._i2((pl + kp * np.minimum(e, 0) - y) / np.sqrt(1 + kp * kp), fd._i2(avant, x - 4.0, .05), .03), .06); return fd._u2(d, b, .22)


''')
r("    f = union(union(brd, brg, r=.10), _ame, r=.32); f = union(f, capsule((0, 25.6, 1.30), (0, 27.1, 2.25), .42), r=.45); f = moins(f, _poche, r=.14)\n",
  "    bras = union(brd, brg, r=.10); f = union(lambda P: _u2v(bras(P), _ame(P), .06 + .26 * np.clip((P[:, 2] - 1.05) / .45, 0, 1)), capsule((0, 25.6, 1.30), (0, 27.1, 2.25), .42), r=.45)\n")
r("r=.07)); f = _au_fut(f, _fut)", "r=.12)); f = _au_fut(f, _entaille(_fut))")
r("prisme(c, PXZ, bas, Y0 + h, .10)", "prisme(c, PXZ, bas, Y0 + h, .15)")
bloc("def _au_fut(f, g):", "def champ_corps(perce=True):", '''def _entaille(f):
    """Renfoncement gauche : le flanc du fut y est dresse par un plan en legere depouille, qui laisse une arete vive derriere [C]."""
    n = np.array([.985, 0, -.174])

    def h(P):
        y = P[:, 1]; return fd._i2(f(P), -fd._i2(1.82 - .058 * np.clip(y - 24.5, -1, 3.6) - P @ n, y - 27.95, .30), .02)
    return h


def _borde():
    """Conge entre un plateau et le col, degre par degre, dessous puis dessus : jamais plus grand que ce dont le bord droit depasse du col, sinon le col gonflerait la ou ils se confondent."""
    a = np.arange(181.0); L = []
    for s, H in ((-1, _COL[:2]), (1, _COL[2:])):
        ze, pe = PLATEAU[s][:2]; d0 = (3.11 * pe - ze) / math.sqrt(1 + pe * pe); an = 180 - math.degrees(math.atan(pe)); c = np.cos(np.radians(a - an)); q = np.where(c > .2, d0 / np.maximum(c, .2), 9)
        L += [np.where(a < an, np.clip(1.4 * (q - K.R_CORPS - E_COL * h), .004, .5), .004) for h in H]
    return L


_BORDE = _borde()


def _au_fut(f, g):
    """Raccord des bras et des goussets au fut : grand conge devant comme derriere, aucun la ou le gousset se confond avec le flanc ; plus serre dans l'angle du renfoncement gauche."""
    def h(P):
        x, y, z = P.T; a = np.degrees(np.arctan2(np.abs(x), z)); i = np.arange(181.0); m = _s((y - 27.45) / .4)[0]; k = _s((y - 27.95) / .3)[0]; db, dh, gb, gh = (np.interp(a, i, c) for c in _BORDE); b = np.where(x < 0, db + (dh - db) * k, gb + (gh - gb) * k)
        r = .50 * np.clip((y - 24.1) / .6, .1, 1) * (1 - .4 * _s((x - .5) / .5)[0] * _s((27.9 - y) / .5)[0] * _s((.5 - z) / .4)[0]); return _u2v(f(P), g(P), r + (np.minimum(b, r) - r) * m)
    return h


def _languette(P):
    """Languette derriere la tete : relief de .045 qui epouse le col, un peu penchee, ronde en bas [C]."""
    return fd._i2(_LG(P), _fut(P) - .045, .02)


''')
r("    f = union(f, inter(prisme(rect(.80, 1.4, .36, 0, 28.9), repere(O, (0, 0, -1), (-1, 0, 0)), 1.5, 3, .02), cylindre((0, 27, 0), (0, 29.10, 0), 2.16, .02), r=.03), r=.05)\n", "    f = union(f, _pres(_languette, (-.6, 27.9, -2.2), (.7, K.Y_SOMMET, -1.4)), r=.05)\n")
r("I4 = np.eye(4)\n", "I4 = np.eye(4)\n_LG = prisme(rect(.62, 1.5, .28, 0, 0), repere((.10, 28.86, 0), (0, 0, -1), (-math.cos(.21), math.sin(.21), 0)), 1.3, 3, .0)\n")
io.open(S, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
