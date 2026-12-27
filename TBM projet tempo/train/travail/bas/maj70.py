P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"
t = open(P, encoding="utf-8").read()


def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


# trous perces apres la reduction : trou de l'ame des deux compas, trou de l'oreille
r("*E_BAS, WC, EP, (-.345, .50), trou=True, pave_=True)", "*E_BAS, WC, EP, (-.345, .50), pave_=True)")
r("(.552, .64, -.045, -.07), R_AXE, trou=True, haut=True, xi=XI_H)", "(.552, .64, -.045, -.07), R_AXE, haut=True, xi=XI_H)")
r("ra=R_AXE_B, trou=False, pave_=False,", "ra=R_AXE_B, pave_=False,")
r("""    if trou:
        f = moins(f, cylindre((TROU[0], TROU[1], -1), (TROU[0], TROU[1], 1), .098, 0), r=.01)
""", "")
r("f = moins(f, cylindre((1, .43, .82), (3, .43, .82), .115, 0), r=.012); f = moins(f, cylindre((-3, 0, 0), (3, 0, 0), R_AXE + .012, 0))", "f = moins(f, cylindre((-3, 0, 0), (3, 0, 0), R_AXE + .012, 0))")
r("def compas(haut):\n", """def percages(haut):
    \"\"\"Trous perces apres la reduction : celui de l'ame, ou passe le collier de la tresse, et celui de l'oreille du compas superieur [P].\"\"\"
    c, o = cercle(-TROU[0] if haut else TROU[0], TROU[1], .098, 16), cercle(.43, .82, .115, 18); T = [(extrusion(c, -.45, .45, fin="train_blanc"), prisme(c, np.eye(4), -.45, .45, 0))]
    return T + [(extrusion(o, 1.2, 2.2, fin="train_blanc").T(PYZ), prisme(o, PYZ, 1.2, 2.2, 0))] if haut else T


def compas(haut):
""")
r("soin = [((-w * abs(TROU[0]), TROU[1], 0), .16), ((-w * .80,", "soin = [((-w * .80,")
r("outils=[] if haut else usinages_genou()", "outils=percages(haut) + ([] if haut else usinages_genou())")
open(P, "w", encoding="utf-8", newline="\n").write(t); print("maj70 ok")
