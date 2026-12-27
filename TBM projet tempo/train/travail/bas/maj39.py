p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
r("ARCHE = [(-1.21, .50), (-1.17, .76), (-1.05, .965), (-.85, 1.09), (-.50, 1.215), (-.20, 1.315), (.04, 1.34), (.28, 1.315), (.60, 1.185), (.88, 1.067), (1.08, .925), (1.17, .77), (1.21, .50)]      # passage entre les pieds, releve face depliee [P]",
  "ARCHE = [(-1.21, .50), (-1.17, .76), (-1.05, .945), (-.85, 1.12), (-.72, 1.205), (-.50, 1.285), (-.35, 1.330), (-.20, 1.385), (.04, 1.42), (.28, 1.360), (.40, 1.310), (.60, 1.248), (.77, 1.171), (.88, 1.110), (1.02, .990), (1.08, .925), (1.17, .77), (1.21, .50)]      # passage entre les pieds du compas inferieur, bord releve sur la photo de face [P]\nARCHE_H = [(-1.21, .50), (-1.17, .76), (-1.05, .965), (-.85, 1.09), (-.50, 1.215), (-.20, 1.315), (.04, 1.34), (.28, 1.315), (.60, 1.185), (.88, 1.067), (1.08, .925), (1.17, .77), (1.21, .50)]      # le meme sur le compas superieur [P]")
r('def arche(ang):\n    """Courbe lisse du passage entre les pieds, un sommet tous les ang degres."""\n    return [(x, y) for x, y, _ in allege(souple([(x, y, 0.0) for x, y in ARCHE], .04), ang)]',
  'def arche(ang, haut=False):\n    """Courbe lisse du passage entre les pieds, un sommet tous les ang degres."""\n    return [(x, y) for x, y, _ in allege(souple([(x, y, 0.0) for x, y in (ARCHE_H if haut else ARCHE)], .04), ang)]')
r("+ arche(5) +", "+ arche(5, haut) +"); r("for q in arche(9.5) if", "for q in arche(9.5, haut) if")
r("fond = [(1.05, 1.262), (.88, 1.345), (.62, 1.435), (.30, 1.565), (0, 1.625), (-.30, 1.58), (-.72, 1.400), (-.91, 1.300), (-1.12, 1.222)]", "fond = [(1.05, 1.300), (.88, 1.375), (.62, 1.460), (.30, 1.580), (0, 1.635), (-.30, 1.590), (-.72, 1.425), (-.91, 1.335), (-1.12, 1.262)]")
r("(1.505, D - d2 - 1.505), (1.505, 1.205)] + fond + [(-1.555, 1.195), (-1.55, 1.75)]", "(1.505, D - d2 - 1.505), (1.505, 1.240)] + fond + [(-1.555, 1.235), (-1.55, 1.75)]")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
