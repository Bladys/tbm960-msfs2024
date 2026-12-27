# -*- coding: utf-8 -*-
"""Boite gauche abaissee a 16,60 (7b222a, ydy4d3), epaules des cornes, aretes basses plus rondes, talon rond derriere la boite (6prd11)."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


r("haut = plan((-2.4, 15.34, 2.2), (-.05, 1, .12))", "haut = plan((-2.4, 15.37, 2.2), (-.05, 1, .12))")
r("inter(prisme(td, PXZ, Y_BORD, 16.2, .05), haut,", "inter(prisme(td, PXZ, Y_BORD, 16.2, .10), haut,")
r("fg = adouci([(16.95, -.72), (16.95, 1.20), (15.36, 1.32), (15.31, 1.60), (15.29, 3), (13.9, 3),", "fg = adouci([(16.60, -.72), (16.60, 1.16), (15.42, 1.28), (15.385, 1.60), (15.36, 3), (13.9, 3),")
r("coin = prisme([(1.97, 15.36), (2.10, 15.31), (2.20, 15.23), (2.28, 15.11), (2.32, 14.96), (2.9, 14.96), (2.9, 15.72), (1.97, 15.72)]",
  "coin = prisme([(2.02, 15.38), (2.14, 15.345), (2.215, 15.285), (2.265, 15.20), (2.285, 15.05), (2.285, 14.90), (2.9, 14.90), (2.9, 15.72), (2.02, 15.72)]")
r("    return union(f, moins(inter(prisme(tg, PXZ, Y_BORD, 17.10, .05), prisme(fg, PYZ, 0, 3.2, .0), r=.07), coin, r=.05), r=.14)\n", '''    # talon rond derriere la boite, au ras du bord bas : r 2,6 de face, sans la marche de la boite
    pied = [(1.0, 1.2), (1.0, 2.50), (.45, 2.61), (-.09, 2.61), (-.41, 2.55), (-.78, 2.465), (-1.06, 2.385), (-1.45, 2.20), (-1.85, 1.62), (-1.6, .6)]
    f = union(f, prisme(adouci(pied, [0, .1, .4, .4, .4, .4, .4, .4, .3, 0]), PXZ, Y_BORD, 14.98, .10), r=.12)
    return union(f, moins(inter(prisme(tg, PXZ, Y_BORD, 17.10, .10), prisme(fg, PYZ, 0, 3.2, .0), r=.07), coin, r=.05), r=.14)
''')
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
