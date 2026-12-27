p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
i = s.index("    f = moins(f, inter(cylindre((oeil[0] - .12, L, 0)"); j = s.index("    for a, b, q in ((-3.0, oeil[0] - .085, .49)")
s = s[:i] + '''    if haut:                                                                                                                           # fil de bavure ebarbe au bout de l'oeil [P]
        c = [(L + .47, wc - .113), (L + R_OEIL + .0065, wc), (L + .47, wc + .113)]; plaques.append((extrusion(c, oeil[0] + .02, oeil[1] - .035, fin="train_blanc").T(PYZ), prisme(c, PYZ, oeil[0] + .02, oeil[1] - .035, 0)))
    else:                                                                                                                              # coins ouverts entre l'oeil et la fourche, etroits et profonds, combles de mastic [P]
        for a, b, x, n in ((oeil[0] - .12, oeil[0], oeil[0] - .015, (-1.0, -.18, 0)), (oeil[1], oeil[1] + .07, oeil[1] + .008, (1.0, -.136, 0))): f = moins(f, inter(cylindre((a, L, 0), (b, L, 0), .68, 0), plan((x, L - .56, 0), norme(n))), r=.012)
''' + s[j:]
r("w = 1 + h * .010 * _onde(j.v, 9.0, g + 1)", "w = 1 + h * .006 * _onde(j.v, 9.0, g + 1)")
r("joint_genou(-.608, .528, -.722, .487, .2) + joint_genou(-.150, .528, -.076, .487, 1.1) + joint_genou(.068, .528, .010, .487, 1.9) + joint_genou(.598, .528, .674, .470, 2.6, .05)", "joint_genou(-.608, .540, -.722, .490, .2) + joint_genou(-.150, .540, -.076, .490, 1.1) + joint_genou(.070, .540, .010, .490, 1.9) + joint_genou(.592, .540, .674, .472, 2.6, .05)")
r("(.845, .415), (.856, .36), (.90, .355), (1.04, .27), (1.04, 0)]", "(.845, .415), (.856, .342), (.90, .335), (1.00, .24), (1.00, 0)]")
r("(.852, 0), (.852, .358), (.89, .354), (.962, .335)", "(.850, 0), (.850, .374), (.89, .372), (.962, .345)")
r("[.88, 1.0, 1.15, 1.36], [.035, .02, 0, -.045]", "[.88, 1.0, 1.15, 1.36], [.022, .018, 0, -.045]")
r("+ ([((1.68, .43, .85), .36), ((X_TRESSE, LH - .45, .15), .22),", "+ ([((1.68, .43, .85), .36), ((X_TRESSE, LH - .45, .15), .22),")
r("if haut else [((1.40, 1.46, .36), .28), ((-1.42, 1.46, .36), .28)])", "if haut else [((1.40, 1.46, .36), .28), ((-1.42, 1.46, .36), .28), ((-.67, LB - .45, .30), .20), ((-.09, LB - .45, .30), .16)])")
r("3240 if haut else 3050)]", "3240 if haut else 3420)]")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
