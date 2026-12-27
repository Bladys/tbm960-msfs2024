p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:140]); s = s.replace(a, b)
r("fond = [(1.02, 1.205), (.70, 1.368), (.30, 1.565), (0, 1.625), (-.30, 1.58), (-.756, 1.396), (-1.06, 1.19)]                 # poche : contour releve face depliee ; angles du bas arrondis au-dessus des pieds [P]",
  "fond = [(1.05, 1.262), (.88, 1.345), (.62, 1.435), (.30, 1.565), (0, 1.625), (-.30, 1.58), (-.72, 1.400), (-.91, 1.300), (-1.12, 1.222)]                 # poche : bord releve sur la photo de face, dans le plan des levres ; bouts ronds au-dessus des pieds [P]")
r("Q = [(xp, t), (xp, D - d - xp), (1.505, D - d2 - 1.505), (1.50, 1.12)] + fond + [(-1.53, 1.09), (-1.55, 1.75)] + haut_g; poche = devant = fd._polygone(adouci(Q, [.05, .30, .14, .24] + [.30] * 7 + [.24, .14, .10, .08], 8))",
  "Q = [(xp, t), (xp, D - d - xp), (1.505, D - d2 - 1.505), (1.505, 1.205)] + fond + [(-1.555, 1.195), (-1.55, 1.75)] + haut_g; poche = devant = fd._polygone(adouci(Q, [.05, .30, .34, .25] + [.30] * 9 + [.42, .14, .10, .08], 8))")
r("(2.10, .33), (1.11, .33), (1.11, 1.13)] + fond + [(-1.11, 1.13), (-1.11, .33)", "(2.10, .33), (1.11, .33), (1.11, 1.13), (1.02, 1.205), (.70, 1.368), (.30, 1.565), (0, 1.625), (-.30, 1.58), (-.756, 1.396), (-1.06, 1.19), (-1.11, 1.13), (-1.11, .33)")
r("np.where(vif, .06, .14))      # bords en boudin, plus vifs sur le dessus du compas superieur [P]",
  "np.where(vif, .06, .14 - .085 * np.clip((1.34 - np.abs(x)) / .12, 0, 1) * np.clip((1.60 - s) / .12, 0, 1)))      # bords en boudin, plus vifs sur le dessus du compas superieur et autour du passage entre les pieds [P]")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
