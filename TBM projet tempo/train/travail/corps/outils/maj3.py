# -*- coding: utf-8 -*-
import io, os
ICI = os.path.dirname(os.path.abspath(__file__)); F = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_corps.py"; S = os.path.join(ICI, "suite.txt")
def edite(f, L):
    s = io.open(f, encoding="utf-8").read()
    for a, b in L:
        assert s.count(a) == 1, (s.count(a), a[:90]); s = s.replace(a, b)
    io.open(f, "w", encoding="utf-8", newline="\n").write(s)
# dessus usine : la fonderie arrondie est tranchee a Y_SOMMET, arete nette
edite(F, [("fd._i2(fd._i2(d, Y_BORD - y, .05), y - K.Y_SOMMET, .24)", "fd._i2(fd._i2(d, Y_BORD - y, .05), y - K.Y_SOMMET - .07, .24)"),
          ("prisme(cb, PXZ, 28.02, K.Y_SOMMET, .05), r=.22)", "prisme(cb, PXZ, 28.02, K.Y_SOMMET + .05, .05), r=.22)")])
edite(S, [
("    if not perce:\n        return f\n    return moins(f, *percages(), r=.0)\n", "    f = inter(f, plan((0, K.Y_SOMMET, 0), UY))                             # dessus usine d'un seul plan\n    if not perce:\n        return f\n    return moins(f, *percages(), r=.0)\n"),
("    nu = union(cylindre((0, K.Y_SOMMET - .012, 0), (0, 30, 0), 1.90, 0), cylindre((2.15, K.Y_SOMMET - .012, 1.95), (2.15, 30, 1.95), 2.0, 0), cylindre((0, 13, 0), (0, 31, 0), 1.375, 0)", "    nu = union(plan((0, K.Y_SOMMET - .006, 0), (0, -1, 0)), cylindre((2.15, K.Y_SOMMET - .11, 1.95), (2.15, 30, 1.95), .515, 0), cylindre((0, 13, 0), (0, 31, 0), 1.375, 0)"),
('"CORPS_FUT", 11600,', '"CORPS_FUT", 11000,'),
# bourrelets de mastic plus ronds
("""    V, F, UV = [], [], []; R = (ri + re) / 2; l = re - ri; arc = (0, l, l + h * .5 - bas, 2 * l + h - bas, 2.6 * l + h - bas, 2.6 * l + 2 * h - 2 * bas)
    for i in range(n):
        t = 2 * math.pi * i / n; k = 1 + a * (.6 * math.sin(2 * t + g) + .5 * math.sin(3 * t + 2.1 * g + 1) + .35 * math.sin(5 * t + 3.3 * g)); q = 1 + .5 * a * (math.sin(3 * t + 1.7 * g) + math.sin(4 * t + g))
        e = max(re * k, ri + .06); c, s = math.cos(t), math.sin(t)
        for r, z in ((ri, bas), (e, bas), (e - .02, h * .45 * q), (ri + (e - ri) * .45, h * q), (ri, h * .82 * q)): V.append((r * c, r * s, z))
    for i in range(n):
        j = (i + 1) % n; u0, u1 = 2 * math.pi * R * i / n, 2 * math.pi * R * (i + 1) / n
        for k in range(5):
            m = (k + 1) % 5; F.append((i * 5 + k, j * 5 + k, j * 5 + m, i * 5 + m)); UV.append([(u0, arc[k]), (u1, arc[k]), (u1, arc[k + 1]), (u0, arc[k + 1])])
    return Piece().ajoute(V, F, UV, fin).T(M)""",
"""    V, F, UV = [], [], []; R = (ri + re) / 2; l = re - ri; arc = (0, l, l + h * .6 - bas, 1.8 * l + h - bas, 1.8 * l + 2 * h - 2 * bas)
    for i in range(n):
        t = 2 * math.pi * i / n; k = 1 + a * (.62 * math.sin(t + g) + .55 * math.sin(2 * t + 2.1 * g + 1) + .20 * math.sin(3 * t + 3.3 * g)); q = 1 + .5 * a * (math.sin(2 * t + 1.7 * g) + math.sin(3 * t + g))
        e = max(re * k, ri + .06); c, s = math.cos(t), math.sin(t)
        for r, z in ((ri, bas), (e, bas), (ri + (e - ri) * .72, h * .80 * q), (ri, h * q)): V.append((r * c, r * s, z))
    for i in range(n):
        j = (i + 1) % n; u0, u1 = 2 * math.pi * R * i / n, 2 * math.pi * R * (i + 1) / n
        for k in range(4):
            m = (k + 1) % 4; F.append((i * 4 + k, j * 4 + k, j * 4 + m, i * 4 + m)); UV.append([(u0, arc[k]), (u1, arc[k]), (u1, arc[k + 1]), (u0, arc[k + 1])])
    p = Piece().ajoute(V, F, UV, fin); p.angle = 75.0; return p.T(M)"""),
("def bavure(M, ri, re, h, g=0.0, n=15, a=.16,", "def bavure(M, ri, re, h, g=0.0, n=16, a=.16,"),
("UX), .20, .375, .07, .7, a=.22)", "UX), .20, .355, .06, .7, a=.16)"), ("5, n=13, a=.15, bas=-.04)", "5, n=14, a=.13, bas=-.04)"),
# bagues creme : plus droites, a peine saillantes
("def bague_creme(y, h, g, n=52, creux=None):", "def bague_creme(y, h, g, n=40, creux=None):"),
("    y0 = c - h / 2 + .022 * np.sin(5 * t + g) + .014 * np.sin(11 * t + 2.3 * g); y1 = c + h / 2 + .020 * np.sin(4 * t + 1.9 * g) + .015 * np.sin(9 * t + .7 * g)\n    N = [(y0, -.06), (y0, .012), (y0 + .05, .042), (y1 - .05, .042), (y1, .012), (y1, -.06)]",
 "    y0 = c - h / 2 + .010 * np.sin(5 * t + g) + .007 * np.sin(9 * t + 2.3 * g); y1 = c + h / 2 + .010 * np.sin(4 * t + 1.9 * g) + .007 * np.sin(8 * t + .7 * g)\n    N = [(y0 + .03, -.06), (y0, .006), (y0 + .055, .032), (y1 - .055, .032), (y1, .006)]"),
("V = np.stack(V, 1).reshape(-1, 3); F, UV = [], []; H = (0, .07, .13, h, h + .06, h + .13, 2 * h + .13)", "V = np.stack(V, 1).reshape(-1, 3); F, UV = [], []; H = (0, .07, .13, h, h + .06, 2 * h + .13); nk = len(N)"),
("""        for k in range(6):
            q = (k + 1) % 6; F.append((i * 6 + k, j * 6 + k, j * 6 + q, i * 6 + q));""", """        for k in range(nk):
            q = (k + 1) % nk; F.append((i * nk + k, j * nk + k, j * nk + q, i * nk + q));"""),
("""    return Piece().ajoute(V, F, UV, "mastic_creme")""", """    p = Piece().ajoute(V, F, UV, "mastic_creme"); p.angle = 80.0; return p"""),
('"mastic_axe", 420,', '"mastic_axe", 380,'),
# axe chrome : moins de facettes la ou l'on ne voit rien
("(-4.80, 0), (-4.80, .37), (-4.75, .42), (-4.36, .42), (-4.36, r), (1.37, r), (1.41, r - .04), (1.41, .33), (1.37, .29), (.20, .29), (.05, 0)], 32, \"chrome\", fins=[\"acier_nu\"] * 4 + [\"chrome\", \"acier_nu\", \"acier_nu\", \"acier_sombre\", \"acier_sombre\", \"acier_sombre\"])",
 "(-4.80, 0), (-4.80, .38), (-4.76, .42), (-4.36, .42), (-4.36, r), (1.37, r), (1.41, r - .04), (1.41, .33), (1.37, .29), (.60, .29), (.60, 0)], 30, \"chrome\", fins=[\"acier_nu\"] * 4 + [\"chrome\", \"acier_nu\", \"acier_nu\", \"acier_sombre\", \"acier_sombre\", \"acier_sombre\"])"),
("(-2.92, .97), (-2.92, r - .03)], 36, \"mastic_creme\"", "(-2.92, .97), (-2.92, r - .03)], 30, \"mastic_creme\""),
("(-3.18, .64), (-3.18, r + .012)], 24,", "(-3.18, .64), (-3.18, r + .012)], 18,"), ("(-4.314, .64), (-4.314, r - .10)], 24,", "(-4.314, .64), (-4.314, r - .10)], 18,"),
("[(-4.54, .39), (-4.54, .80), (-4.51, .84), (-4.44, .84), (-4.41, .80), (-4.41, .39)], 36,", "[(-4.54, .39), (-4.54, .81), (-4.51, .84), (-4.41, .84), (-4.41, .39)], 30,"),
("for k in range(6)]\n    p = p + bloc(C, 0, .21, .025, \"or_verin\", bas=.015, trous=[cercle(0, 0, .40, 16)]).T(M)", "for k in range(6)]\n    p = p + bloc(C, 0, .21, .025, \"or_verin\", trous=[cercle(0, 0, .40, 14)]).T(M)"),
# arret d'axe
("(-.012, .285), (.035, .285), (.045, .275), (.045, .13)], 20, n, ferme=True)", "(-.012, .285), (.040, .285), (.045, .13)], 18, n, ferme=True)"),
("[(-.62, 0), (-.62, .12), (.03, .12), (.03, .25), (.15, .25), (.19, .21), (.19, .115), (.12, .10), (.12, 0)], 20, n, fins=[n] * 6 + [\"acier_nu\"] * 2)", "[(-.62, 0), (-.62, .12), (.03, .12), (.03, .25), (.15, .25), (.19, .21), (.19, .115), (.12, .10), (.12, 0)], 18, n, fins=[n] * 6 + [\"acier_nu\"] * 2)"),
# tourillons
("(7.40, .39), (7.37, .36)], 26, \"acier_nu\", ferme=True, fins=[\"acier_nu\"] * 5 + [\"acier_sombre\"])", "(7.40, .36)], 26, \"acier_nu\", ferme=True, fins=[\"acier_nu\"] * 4 + [\"acier_sombre\"])"),
("[(5.962, .56), (5.962, .90), (5.985, .925), (6.075, .925), (6.10, .90), (6.10, .56)], 28,", "[(5.962, .56), (5.962, .925), (6.075, .925), (6.10, .90), (6.10, .56)], 28,"),
("[(av - .01, .175), (av - .01, .40), (av + .035, .40), (av + .05, .385), (av + .05, .175)], s * X_ARRET, Y_ARRET, 26,", "[(av - .01, .175), (av - .01, .40), (av + .05, .395), (av + .05, .175)], s * X_ARRET, Y_ARRET, 24,"),
("s * X_ARRET, Y_ARRET, 18, \"acier_nu\", ferme=True, fins=[blanc] * 4", "s * X_ARRET, Y_ARRET, 16, \"acier_nu\", ferme=True, fins=[blanc] * 4"),
])
print("ok")
