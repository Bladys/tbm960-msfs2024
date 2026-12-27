# -*- coding: utf-8 -*-
"""Bas de jupe : dessous plat coupe d'un seul plan, paroi avant ramenee a r 2,335 devant l'index, hauteurs prises par rapport a l'axe haut du compas (13,25) et aux boulons de la nervure (16,40),
seules references qui s'accordent sur les deux vues de cote et sur la photo de face, quelle que soit sa camera : bord 14,44, butees 14,45 a 15,05, dessus de boite 16,42."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


r("Y_BORD = K.Y_JUPE + .42                           # bord bas de la jupe : 14,63 sur le 960 de face (la bouche y est centree sur l'axe), 14,5 sur la piece de TBM 700, 14,33 de cote",
  "Y_BORD = K.Y_JUPE + .24                           # bord bas de la jupe : 1,19 au-dessus de l'axe haut du compas et 1,96 sous le boulon bas du phare, sur les trois photos [P]")
r("return fd._i2(fd._i2(d, Y_BORD - y, .05), y - K.Y_SOMMET - .07, .24)\n", '''return fd._i2(fd._i2(d, Y_BORD - .5 - y, .05), y - K.Y_SOMMET - .07, .24)


def _i2v(a, b, r):
    """fonte._i2 avec un rayon d'arete qui varie d'un point a l'autre."""
    return np.minimum(-r, np.maximum(a, b)) + np.hypot(np.maximum(r + a, 0), np.maximum(r + b, 0))


R_AVANT = 2.335                                   # paroi avant : l'index du collier tournant passe devant a 2,36


def _fut_jupe():
    """Fut avec la paroi avant de la jupe, cylindrique sur toute la largeur que balaie l'index."""
    g = union(_fut, inter(cylindre((0, Y_BORD - .5, 0), (0, 15.60, 0), R_AVANT, .05), plan((0, 0, .9), (0, 0, -1)), r=.02), r=.55)
    return lambda P: fd._i2(g(P), np.hypot(P[:, 0], P[:, 2]) - R_AVANT, .06)
''')
i, j = s.index("def _jupe(f):"), s.index("def _ame(P):")
s = s[:i] + '''def _jupe(f):
    """Bas de la jupe : talon epais et cornes qui portent les butees, boite plate a gauche. Contours en plan (Z, X), vus de dessous ; tout descend trop bas, un seul plan coupe le dessous a la fin."""
    arr = lambda sg: [((2.45 - .09 * k / 8) * math.cos(math.radians(100 + 80 * k / 8)), sg * (2.45 - .09 * k / 8) * math.sin(math.radians(100 + 80 * k / 8))) for k in range(9)]; yb = Y_BORD - .5
    ar = inter(cylindre((0, yb, 0), (0, 15.40, 0), 2.36, .22), plan((0, 0, -1.3), (0, 0, 1)), r=.02); f = union(f, ar, r=.50)
    # cornes : flanc interieur et face avant suivent l'index braque a 28 degres (vus de dessous sur la piece reelle), la butee les coiffe
    fond = lambda sg: [(-1.9, 0), (0, sg * .6), (1.5, sg * 1.15), _corne(2.20, .195, sg)]
    td = adouci([_corne(3.04, .195, -1), _corne(3.04, .675, -1), (1.2, -2.37), (.2, -2.46)] + arr(-1)[1:] + fond(-1), [.03, .14, .5, .5] + [0] * 10 + [.1, 0])
    f = union(f, inter(prisme(td, PXZ, yb, 16.2, .0), plan((-2.4, 15.19, 2.2), (-.05, 1, .12)), plan((0, 14.82, -1.75), (0, .5, -.87)), r=.20), r=.18)
    # talon rond derriere la boite, au ras du bord bas
    pied = [(-.2, 1.2), (-.2, 2.44), (-.70, 2.45), (-1.06, 2.385), (-1.45, 2.20), (-1.85, 1.62), (-1.6, .6)]
    f = union(f, prisme(adouci(pied, [0, 0, .3, .4, .4, .3, 0]), PXZ, yb, 14.80, .10), r=.10)
    # corne gauche et boite d'un seul bloc : le flanc file droit de la face avant jusqu'a l'arete arriere ; arete haute ronde sur la corne, vive sur la boite
    tg = prisme(adouci([_corne(3.04, .195), _corne(3.04, .675), (1.5, 2.45), (.6, 2.60), (.05, 2.625), (-.42, 2.56), (-.74, 2.47), (-.80, 2.36)] + arr(1)[2:] + fond(1), [.03, .14, .4, .4, .4, .3, .08, .1] + [0] * 9 + [.1, 0]), PXZ, yb, 17.10, .0)
    fg = prisme(adouci([(16.42, -.72), (16.42, 1.16), (15.24, 1.28), (15.205, 1.60), (15.18, 3), (13.5, 3), (13.5, -3), (14.67, -3), (15.12, -1.5), (15.27, -1.05), (15.52, -.72)], [.05, .16, .16, .12, 0, 0, 0, 0, .3, .3, .2]), PYZ, 0, 3.2, .0)
    boite = lambda P: _i2v(tg(P), fg(P), .07 + .13 * np.clip((P[:, 2] - 1.25) / .3, 0, 1) * np.clip((15.7 - P[:, 1]) / .3, 0, 1)); f = union(f, boite, r=.14)
    return lambda P: _i2v(f(P), Y_BORD - P[:, 1], .05 + .05 * np.clip((np.hypot(P[:, 0], P[:, 2]) - 2.42) / .12, 0, 1))


''' + s[j:]
r("    fut = _fut\n", "    fut = _fut_jupe()\n")
r("Y_BUTEE = (14.64, 15.24)", "Y_BUTEE = (14.45, 15.05)")
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
