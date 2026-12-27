# -*- coding: utf-8 -*-
"""Bas de jupe, arriere : la boite s'arrete net sur son arete arriere, coin haut rabattu, coin bas mange par le bourrelet ; bourrelet rond d'une seule venue derriere elle, plus haut et moins large (contour du dessous relu avec la bonne pose de la camera)."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


r('''    ar = inter(cylindre((0, yb, 0), (0, 15.40, 0), 2.36, .22), plan((0, 0, -1.3), (0, 0, 1)), r=.02); f = union(f, ar, r=.50)
''', '''    ar = inter(cylindre((0, yb, 0), (0, 15.52, 0), 2.36, .26), plan((0, 0, -1.3), (0, 0, 1)), r=.02); f = union(f, ar, r=.50)
''')
r('''plan((0, 14.82, -1.75), (0, .5, -.87)), r=.20), r=.18)
    # talon rond derriere la boite, au ras du bord bas
    pied = [(-.2, 1.2), (-.2, 2.44), (-.70, 2.45), (-1.06, 2.385), (-1.45, 2.20), (-1.85, 1.62), (-1.6, .6)]
    f = union(f, prisme(adouci(pied, [0, 0, .3, .4, .4, .3, 0]), PXZ, yb, 14.80, .10), r=.10)
''', '''plan((0, 14.94, -1.75), (0, .5, -.87)), r=.20), r=.18)
    # bourrelet rond derriere la boite, de l'arete arriere jusqu'au bourrelet du dos
    pied = [(.6, 1.2), (.6, 2.48), (-.30, 2.50), (-.62, 2.46), (-.95, 2.355), (-1.25, 2.16), (-1.50, 1.96), (-1.75, 1.70), (-2.0, 1.32), (-1.7, .6)]
    f = union(f, prisme(pied, PXZ, yb, 15.56, .30), r=.30)
''')
r('''(.05, 2.625), (-.42, 2.56), (-.74, 2.47), (-.80, 2.36)] + arr(1)[2:] + fond(1)''', '''(.05, 2.625), (-.42, 2.575), (-.80, 2.50), (-.9, 2.3)] + arr(1)[2:] + fond(1)''')
r('''    fg = prisme(adouci([(16.42, -.72), (16.42, 1.16), (15.24, 1.28), (15.205, 1.60), (15.18, 3), (13.5, 3), (13.5, -3), (14.67, -3), (15.12, -1.5), (15.27, -1.05), (15.52, -.72)], [.05, .16, .16, .12, 0, 0, 0, 0, .3, .3, .2]), PYZ, 0, 3.2, .0)
    boite = lambda P: _i2v(tg(P), fg(P), .07 + .13 * np.clip((P[:, 2] - 1.25) / .3, 0, 1) * np.clip((15.7 - P[:, 1]) / .3, 0, 1)); f = union(f, boite, r=.14)
''', '''    fg = prisme(adouci([(16.29, -.72), (16.46, -.36), (16.46, 1.05), (15.32, 1.02), (15.205, 1.60), (15.18, 3), (13.5, 3), (13.5, .02), (14.40, -.08), (14.88, -.42), (15.26, -.72)], [.08, .12, .06, .20, .12, 0, 0, 0, .1, .4, .3]), PYZ, 0, 3.2, .0)
    boite = lambda P: _i2v(tg(P), fg(P), .07 + .13 * np.clip((P[:, 2] - 1.12) / .3, 0, 1) * np.clip((15.7 - P[:, 1]) / .3, 0, 1) + .05 * np.clip((-.30 - P[:, 2]) / .3, 0, 1)); f = union(f, boite, r=.17)
''')
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
