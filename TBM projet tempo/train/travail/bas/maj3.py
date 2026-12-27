p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:90]; s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
def coupe(a, b, t):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + t + s[j:]
coupe("def essieu():", "def boulon_essieu():", '''def essieu():
    """Essieu tubulaire fixe."""
    r = K.MOYEU["axe_r"]; a, b = K.MOYEU["axe_x"]
    return revx([(a + .10, .47), (a + .10, r - .03), (a + .13, r), (b - .10, r), (b - .07, r - .03), (b - .07, .50), (b - .10, .47)], YE, ZE, 32, "acier_nu", ferme=True)


def entretoise():
    """Entretoise doree : collerette contre le moyeu de la fourche, fut contre le roulement [P] piece demontee, raccourcie a la place laissee par la roue."""
    e = X0M - .015; ri = K.MOYEU["axe_r"] + .012
    return revx([(1.895, ri), (1.895, .69), (1.91, .71), (1.955, .71), (1.99, .76), (e - .15, .955), (e - .135, .985), (e - .02, .985), (e, .965), (e, ri)], YE, ZE, 32, "or_verin", ferme=True)


def ecrou_essieu():
    """Ecrou d'aluminium en coupelle, deux crans, vis de blocage dans l'un d'eux [P] piece demontee ; memes cercles sur N961PG vu de droite."""
    a = K.MOYEU["axe_x"][0]; ri = K.MOYEU["axe_r"] + .012; t0 = .6
    o = objet(revx([(-1.925, ri), (-1.925, .84), (-1.945, .86), (-2.05, .86), (-2.06, .83), (-2.085, .83), (-2.09, .975), (-2.105, .99), (a + .02, .99), (a, .97), (a, .89), (a + .02, .87), (a + .20, .87), (a + .22, .86), (a + .22, .70), (a + .17, .69), (a + .17, ri)], YE, ZE, 40, "alu_brut", ferme=True).T(K.T2H), "BAS_ECROU_ESSIEU")
    R = [K.T2H @ repere((0, YE, ZE), (0, math.sin(t), math.cos(t)), UX) for t in (t0, t0 + math.pi)]
    T = [objet(boite((a - .1, a + .19), (-.15, .15), (.80, 1.1), "alu_brut").T(m), "c%d" % i) for i, m in enumerate(R)]; booleen(o, T); jette(*T)
    v = objet((tige(.80, .955, .075, 10, "visserie") + six_pans(.20, .05, fin="visserie", z0=.95)).T(R[0] @ tra(a + .10, 0, 0)), "v"); booleen(o, [v], "UNION"); jette(v); nettoie(o); deplie(o); return o


''')
coupe("def boulon_essieu():", "# ================================================================== mastic noir", '''def boulon_essieu():
    """Boulon qui retient l'essieu, a l'avant du moyeu, noye sous un dome de mastic sombre."""
    M = repere((4.47, YE + .04, ZE + .90), UZ, UX); f = inter(cylindre((0, 0, 0), (0, 0, .42), .41, .02), boule((0, 0, -.60), 1.01), r=.06)
    return fonderie(bosse(f, .010, 6.0, 1.0), (-.50, -.50, -.05), (.50, .50, .48), "BAS_BOULON_ESSIEU", 420, "mastic_noir", M=K.T2H @ M, pas=.035, nettes=False)


''')
# tige chromee avec son bouchon de fond
coupe("def piston():", "# ================================================================== 4 et 5. compas", '''def piston():
    """Tube chrome de l'amortisseur, creux en haut ; son fond clair affleure sous la tete de fourche."""
    y0, y1 = K.PISTON_Y; P = [(Y0F - .005, 0), (Y0F, .40), (Y0F + .015, .49), (Y0F + .05, .52), (y0, .52), (y0, RT - .03), (y0 + .03, RT), (y1 - .03, RT), (y1, RT - .03), (y1, .72), (y1 - 1.4, .70), (y1 - 1.5, 0)]
    return revy(P, 48, "chrome", fins=["alu_brut"] * 5 + ["chrome"] * 6)


''')
coupe("def bouchon():", "# ================================================================== 9. tresse de masse", "")
coupe('    if groupe == "COULISSANT":', "def graisseurs(haut):", "")
r('''def freinage(groupe):
    """Fils a freiner torsades et goupilles."""
''', '')
r('''    return tige(-.02, .05, .27, 20, "acier_nu").T(M) + six_pans(.40, .17, fin="acier_phosphate", z0=.045).T(M @ rot("Z", 12)) + tige(.2, .30, .10, 10, "acier_nu").T(M)''',
  '''    fil = cable([(x + .17, y + .05, -1.36), (x + .30, y + .02, -1.43), (x + .38, y - .03, -1.34)], .016, 5, "inox", .1)
    return tige(-.02, .05, .27, 20, "acier_nu").T(M) + six_pans(.40, .17, fin="acier_phosphate", z0=.045).T(M @ rot("Z", 12)) + tige(.2, .30, .10, 10, "acier_nu").T(M) + fil''')
r('''        ("BAS_BOUCHON", C, bouchon(), "Bouchon du fond de l'amortisseur", "[P] [E]", (0, -19, 0), {}),\n''', '')
r('''        ("BAS_ESSIEU", C, essieu(), "Essieu fixe, entretoise dorée, écrou et capuchon", "[P] [C]", (-9, -15, 0), {}),\n''',
  '''        ("BAS_ESSIEU", C, essieu(), "Essieu fixe : la roue tourne autour, sur ses deux roulements", "[P] [C]", (-9, -15, 0), {}),
        ("BAS_ENTRETOISE", C, entretoise(), "Entretoise dorée, entre la fourche et le roulement gauche", "[P] [E]", (-3, -15, 0), {}),
        ("BAS_ECROU_ESSIEU", C, ecrou_essieu(), "Écrou d'essieu à crans et sa vis de blocage", "[P]", (-13, -15, 0), {}),\n''')
r('''        ("BAS_FREINAGE_TETE", C, freinage(C), "Fils à freiner de la fourche", "[E]", (0, -15, 6), dict(niv=1)),\n''', '')
open(p, "w", encoding="utf-8").write(s); print("ok")
