p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:110]; s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
r("R_AXE, R_AXE_INT = .405, .315                     # axes creux des pivots [P]", "R_AXE, R_AXE_B = .405, .362                       # axes creux des pivots, superieur et inferieur [P]")
r("av=.435, pied=(.51, .585, 0, -.12), rc=.42,", "av=.42, pied=(.51, .585, 0, -.12, .315), rc=.43, ra=R_AXE_B,")
r("puis rayon et centre (s, w) du cote oppose ; rc : rayon du chambrage.", "puis rayon et centre (s, w) du cote oppose, et rayon des pastilles ; rc : rayon du chambrage ; ra : rayon de l'axe.")
r("r1, rp, sp, wp = pied", "r1, rp, sp, wp, rd = pied")
r("coin = prisme([(0, 0), (1.35, 0), (1.35, e + .06), (0, r1 + .01)], PYZ, a, b, .08)", "coin = prisme([(0, 0), (1.03, 0), (1.03, e + .07), (0, r1 + .02)], PYZ, a, b, .08)")
r("(c * xm, .12, av), .312, .012), r=.02); f = moins(f, cylindre((c * xm, .12, av), (c * xm, .12, av + .6), .312, 0), r=.010)", "(c * xm, .12, av), rd, .012), r=.02); f = moins(f, cylindre((c * xm, .12, av), (c * xm, .12, av + .6), rd, 0), r=.010)")
r("f = moins(f, cylindre((-3, 0, 0), (3, 0, 0), R_AXE + .012, 0), cylindre((-3, L, 0), (3, L, 0), .30, 0))", "f = moins(f, cylindre((-3, 0, 0), (3, 0, 0), ra + .012, 0), cylindre((-3, L, 0), (3, L, 0), .30, 0))")
r(".29, .56, (.552, .59, -.045, -.05), .50,", ".29, .56, (.552, .59, -.045, -.05, .275), .50, R_AXE,")
# axe : rayon propre a chaque pivot
r("def axe_pivot(y, z, x0, x1, xi, rj, off, rc, pas, bord):", "def axe_pivot(y, z, ra, x0, x1, xi, rj, off, rc, pas, bord):")
i = s.index("def axe_pivot("); j = s.index("def froisse_x("); t = s[i:j].replace("ri = R_AXE_INT; t = .212", "ri = ra - .09; t = .212").replace("R_AXE", "ra"); s = s[:i] + t + s[j:]
r("rc : rayon du chambrage ; pas : profondeur du premier diametre ;", "ra : rayon de l'axe ; rc : rayon du chambrage ; pas : profondeur du premier diametre ;")
r("axe_pivot(YH, ZH, -1.90,", "axe_pivot(YH, ZH, R_AXE, -1.90,"); r("axe_pivot(YB, ZB, -1.90, 1.97, 1.10, .60, (.078, -.045), .42, .04, (.006, .39))", "axe_pivot(YB, ZB, R_AXE_B, -1.90, 1.97, 1.10, .60, (.078, -.045), .43, .04, (-.02, R_AXE_B + .004))")
r("3620 if haut else 3470", "3700 if haut else 3640")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
