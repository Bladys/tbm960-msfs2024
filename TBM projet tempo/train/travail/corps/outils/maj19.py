# -*- coding: utf-8 -*-
"""Nervure du phare : contour de cote releve sur la fonderie demontee (coin haut rond, bas en grand arrondi), embase large de part et d'autre a la place du second bossage."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


r('''    # nervure du phare
    N = K.NERVURE_PHARE; f = union(f, pave(repere((0, sum(N["y"]) / 2, (N["z"][0] + N["z"][1]) / 2 - .1), UZ, UX), N["x"][1] - N["x"][0], N["y"][1] - N["y"][0], N["z"][1] - N["z"][0] + .2, .035), r=.09)
''', '''    # nervure du phare : embase large, en toit, puis joue a flancs dresses ; coin haut rond, bas en grand arrondi qui rejoint l'evasement de la jupe [C] [P]
    N = K.NERVURE_PHARE; zf = N["z"][1]
    f = union(f, prisme([(1.2, -.48), (1.98, -.48), (2.17, -.22), (2.17, .22), (1.98, .48), (1.2, .48)], PXZ, 15.90, 18.42, .06), r=.10)
    f = union(f, prisme(adouci([(18.60, 1.3), (18.56, 2.05), (18.47, zf), (16.30, zf), (16.00, zf - .30), (15.90, zf - .62), (15.90, 1.3)], [0, 0, .22, .30, .20, 0, 0]), PYZ, *N["x"], .03), r=.05)
''')
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
