# -*- coding: utf-8 -*-
"""Peau arriere des goussets relue par photometrie (t119 a t122, photom.py) : inclinee en bas, une crete a 26,35, puis presque verticale jusqu'au plateau ; plus en avant a gauche qu'a droite ; petit arrondi entre
le dessous et la peau, qui grandit vers le tube. maj34.py <sortie> : part de pieces_v28.py (= maj33)."""
import io, sys
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/corps/pieces_v28.py"; S = sys.argv[1]; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


def bloc(a, b, neuf):
    global s
    assert s.count(a) == 1 and s.count(b) == 1, (s.count(a), s.count(b), a[:60], b[:60]); i, j = s.index(a), s.index(b); assert i < j; s = s[:i] + neuf + s[j:]


bloc("_FA = _lisse(np.clip(", "# plateaux : bord arriere en plan", '''# peau arriere (Z) de chaque gousset, a |X| = 2,9 a droite et 2,2 a gauche : inclinee, une crete a 26,35, puis elle recule doucement en montant ; elle avance de .18 par pouce vers l'exterieur [C]
_CRETE = lambda bas, haut: _lisse(np.maximum(np.minimum(bas, haut), -.36), 30, .13)
_PA = {-1: _CRETE(.04 + .67 * (_YG - 25.2), .80 - .08 * (_YG - 26.4)), 1: _CRETE(np.minimum(_FG - .47, .09 + 1.2 * (_YG - 25.0)), 1.08 - .36 * (_YG - 26.35))}; _QA = {s: np.gradient(t, .02) for s, t in _PA.items()}
_RA = _s((_YG - 24.35) / .5)[0]                                                                                                            # arrondi entre le dessous et la peau arriere : il nait au bas du gousset
''')
r("28.02, .38), 1: (.53, 1.12, Y0 + .865, 27.90, .55)}", "28.02, .38), 1: (.53, 1.12, Y0 + .865, 27.90, .12)}")
bloc("    # la peau arriere, plane pres du fut,", "    d = fd._i2(fd._i2(y - ni + .10, _dessous(x, y), .07), avant, .10);", '''    # la peau arriere s'efface vers l'exterieur dans l'arriere du tube ; au-dessus de l'axe elle ne depasse pas le bord du plateau
    cote = lambda T: np.where(g, yi(T[1]), yi(T[-1])); fa = np.maximum(cote(_PA) + .18 * np.where(g, _s((y - 26.2) / .4)[0] * (x - 2.2), x - 2.9), -.36); rt = np.where(g, .81, 1.0); t = np.abs(y - Y0) / rt
    tube = Z0 - rt * np.where(t < .85, np.sqrt(np.clip(1 - t * t, .2, 1)), np.maximum(.527 - 1.6 * (t - .85), 0)); w = _s((x - 3.6) / 1.3)[0]; v = _s((y - 27.15) / .45)[0]
    A, B = w * (np.maximum(tube - fa, 0) + .06), v * np.maximum(np.minimum(bord + .05, tube + .02) - fa, 0); arr = (fa + (A + B + np.sqrt((A - B) ** 2 + .0036) - .06) / 2 - z) / np.sqrt(1.03 + cote(_QA) ** 2 + w * w + 1.4 * v * v * _s((x - 2.4) / 1.2)[0])
''')
r("d = _i2v(d, arr, yi(_RA))", "d = _i2v(d, arr, .05 + yi(_RA) * (np.where(g, .10, .20) + .45 * _s((x - 3.5) / 1.2)[0]) * (1 - _s((y - 26.9) / .5)[0]))")
r("return fd._u2(d, b, .22)", "return fd._u2(d, b, .32)")
r(".06 + .26 * np.clip((P[:, 2] - 1.05) / .45, 0, 1))", ".06 + .26 * np.maximum(np.clip((P[:, 2] - 1.05) / .45, 0, 1), .7 * np.clip((27.1 - P[:, 1]) / .4, 0, 1)))")
r("* (1 - .4 * _s((x - .5) / .5)[0] * _s((27.9 - y) / .5)[0]", "* (1 - .2 * _s((x - .5) / .5)[0] * _s((27.9 - y) / .5)[0]")
io.open(S, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
