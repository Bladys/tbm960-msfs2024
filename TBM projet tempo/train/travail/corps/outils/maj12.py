# -*- coding: utf-8 -*-
"""Bas de jupe remonte de .12 in : sur 6prd11 le dessous est le plan Y 14,63 (bouche centree sur l'axe, r 2,35, coins au meme endroit que sur la piece de TBM 700)."""
import io
F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; s = io.open(F, encoding="utf-8").read()


def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)


r("Y_BORD = K.Y_JUPE + .30                           # bord bas de la jupe : 14,63 sur le 960 de face, 14,33 de cote, 14,5 sur la piece de TBM 700",
  "Y_BORD = K.Y_JUPE + .42                           # bord bas de la jupe : 14,63 sur le 960 de face (la bouche y est centree sur l'axe), 14,5 sur la piece de TBM 700, 14,33 de cote")
r("haut = plan((-2.4, 15.22, 2.2), (-.05, 1, .12))", "haut = plan((-2.4, 15.34, 2.2), (-.05, 1, .12))")
r("(15.24, 1.32), (15.19, 1.60), (15.17, 3), (13.9, 3),", "(15.36, 1.32), (15.31, 1.60), (15.29, 3), (13.9, 3),")
r("coin = prisme([(1.97, 15.24), (2.10, 15.19), (2.20, 15.11), (2.28, 14.99), (2.32, 14.84), (2.9, 14.84), (2.9, 15.6), (1.97, 15.6)]", "coin = prisme([(1.97, 15.36), (2.10, 15.31), (2.20, 15.23), (2.28, 15.11), (2.32, 14.96), (2.9, 14.96), (2.9, 15.72), (1.97, 15.72)]")
r("Y_BUTEE = (14.53, 15.13)", "Y_BUTEE = (14.64, 15.24)")
io.open(F, "w", encoding="utf-8", newline="\n").write(s); print("ok", len(s))
