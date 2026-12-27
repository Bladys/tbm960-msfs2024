# troisieme tour
p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:100]; s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
def coupe(a, b, t):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + t + s[j:]
# 1. pastilles du dessus du compas superieur : 0,06 plus hautes
r('def forge(L, oeil, col, gauche, e, trou=False, pave_=False):', 'def forge(L, oeil, col, gauche, e, av=.445, trou=False, pave_=False):')
r('e : demi-epaisseur courante des bords."""', 'e : demi-epaisseur courante des bords ; av : hauteur des grandes pastilles."""')
r('bos = union(cylindre((c * x0, 0, 0), (c * x1, 0, 0), .475, .045)', 'bos = union(cylindre((c * x0, 0, .445 - av), (c * x1, 0, .445 - av), .475, .045)' if False else 'bos = union(cylindre((c * x0, 0, 0), (c * x1, 0, 0), av + .03, .045)')
r('cylindre((c * xm, .07, .05), (c * xm, .07, .445), .322, .012)', 'cylindre((c * xm, .07, .05), (c * xm, .07, av), .322, .012)')
r('m = forge(LH, (-OEIL_H[1], -OEIL_H[0]), -.01, -.88, .29)', 'm = forge(LH, (-OEIL_H[1], -OEIL_H[0]), -.01, -.88, .29, .505)')
# 2. epaules de la patte
r('prof = adouci([(YH - .60, .4), (haut - .03, .4), (haut - .03, ZH + .30), (YH + .35, ZH + .655), (YH - .20, ZH + .655), (YH - .60, ZH + .1)], [0, 0, .35, .2, .2, .1], 15)',
  'prof = adouci([(YH - .60, .4), (haut - .03, .4), (haut - .03, ZH + .48), (YH + .55, ZH + .67), (YH - .20, ZH + .67), (YH - .60, ZH + .1)], [0, 0, .15, .2, .2, .1], 15)')
# 3. mastics
r('dome = bosse(inter(e, plan((0, 0, 2.98), (0, 0, -1)), r=.02), .017, 7.5, .7); L = [dome]', 'dome = bosse(bosse(inter(e, plan((0, 0, 2.98), (0, 0, -1)), r=.02), .020, 7.5, .7), .011, 17.0, 1.7); L = [dome]')
r('"BAS_MASTIC_COLLIER", 1400', '"BAS_MASTIC_COLLIER", 1350'); r('"BAS_MASTIC_GENOU", 1500', '"BAS_MASTIC_GENOU", 1350'); r('"BAS_MASTIC_TETE", 1400', '"BAS_MASTIC_TETE", 1300')
r('L = [bosse(cone, .014, 6.0, 1.9)]', 'L = [bosse(bosse(cone, .016, 6.0, 1.9), .009, 15.0, .6)]')
r('r=.04), .012, 7.0, .5); cos =', 'r=.04), .014, 7.0, .5); dome = bosse(dome, .009, 16.0, 2.9); cos =')
# 4. entretoises des pivots : une seule revolution, deux joints noirs et une rondelle au milieu
coupe('    for c in (1, -1):\n        b0, b1 = xi + .012', 'def ecrou6(', '''    b0, b1 = xi + .008, X_PIED[0] - .008; m0, m1 = b0 + .36 * (b1 - b0), b0 + .64 * (b1 - b0); P = [(b0, R_AXE + .01), (b0, .56), (m0 - .006, .575), (m0, .535), (m1, .535), (m1 + .006, .58), (b1, .555), (b1, R_AXE + .01)]
    for c in (1, -1):
        j = revx([(c * u, q) for u, q in P][::c], y, z, 24, "mastic_noir", ferme=True, fins=(["mastic_noir"] * 3 + ["acier_nu"] + ["mastic_noir"] * 4) if c > 0 else (["mastic_noir"] * 3 + ["acier_nu"] + ["mastic_noir"] * 4))
        d = j.v - [0, y, z]; R = np.hypot(d[:, 1], d[:, 2]); w = 1 + np.where(R > .55, .018 * _onde(j.v, 9.0, c + y), 0); j.v = j.v * [1, 0, 0] + np.stack([0 * R, y + d[:, 1] * w, z + d[:, 2] * w], 1); a = a + j
    return a


''')
r('(x1, R_AXE_INT)], y, z, 24, "acier_nu", ferme=True)', '(x1, R_AXE_INT)], y, z, 22, "acier_nu", ferme=True)')
# 7. fourche : gorge de revolution, fenetre moins profonde, bras arrete dans le moyeu, plaque plus haute, lamage au ras du dome
r('''    A = [math.radians(q) for q in np.linspace(-52, 52, 9)]; f = moins(f, boudin([(1.53 * math.sin(q), 8.075, 1.53 * math.cos(q)) for q in A], [.185] * 9, (UZ, .55)), r=.07)     # gorge sous le nez : le bas de la tete ressort en levre [P]''',
  '''    gorge = lambda P: (np.hypot((P[:, 1] - 8.085) / .19, (np.hypot(P[:, 0], P[:, 2]) - 1.55) / .115) - 1) * .115                         # gorge sous le nez : le bas de la tete ressort en levre [P]
    f = moins(f, inter(gorge, plan((0, 0, 1.02), (0, 0, -1.0)), r=.08), r=.06)''')
r('(XB, 3.4, .21), (XB, 1.7, .27), (XB, 0, ZE)]); r = [1.0, 1.0, 1.0, .985, .955, .94, .935, .93, .925, .92, RB, RB, RB, RB]', '(XB, 3.4, .21), (XB, 1.7, .27), (XB, .75, ZE)]); r = [1.0, 1.0, 1.0, .985, .955, .94, .935, .93, .925, .92, RB, RB, RB, RB]')
r('(XB + .08, .75, ZE), RB - .02, .97)', '(XB + .08, .85, ZE), RB - .02, .97)')
r('ZE + .84), UZ, UX), 1.22, .65, .41, .03), r=.02)', 'ZE + .84), UZ, UX), 1.22, .65, .42, .03), r=.015)')
r('(4.47, YE + .04, 3), .50, .02), r=.012)', '(4.47, YE + .04, 3), .425, .01), r=.012)')
r('f = moins(f, prisme(c, np.eye(4), 2.80, 4, .05), r=.02)', 'f = moins(f, prisme(c, np.eye(4), 2.935, 4, .03), r=.02)')
r('(y0 + y1) / 2, 2.80), UZ, UX), x1 - x0 - .06, y1 - y0 - .06, .05, 0)', '(y0 + y1) / 2, 2.935), UZ, UX), x1 - x0 - .06, y1 - y0 - .06, .05, 0)')
r('cylindre((.03, 8.985, 2.77), (.03, 8.985, 3.05), .27, .02)', 'cylindre((.03, 8.985, 2.90), (.03, 8.985, 3.05), .27, .02)')
# 9. budget
r('"BAS_FOURCHE", 7000', '"BAS_FOURCHE", 6600'); r('"BAS_COLLIER", 4000', '"BAS_COLLIER", 3700'); r('"BAS_COMPAS_HAUT", 4200', '"BAS_COMPAS_HAUT", 3950'); r('"BAS_COMPAS_BAS", 4200', '"BAS_COMPAS_BAS", 3950'); r('"BAS_BOULON_ESSIEU", 420', '"BAS_BOULON_ESSIEU", 380')
r('def ruban(points, l=.19, e=.055, fin="tresse_metal", pas=.35, d=(1.0, 0, 0)):', 'def ruban(points, l=.17, e=.05, fin="tresse_metal", pas=.42, d=(1.0, 0, 0)):'); r('return balaye(souple(points, pas), 1.0, 10, fin, aplat=(l / 2, e / 2, d))', 'return balaye(souple(points, pas), 1.0, 8, fin, aplat=(l / 2, e / 2, d))')
# 6. tresse, manchon, colliers
coupe("def tresse_haut():", "def tresse_tete():", '''def tresse_haut():
    """Tresse sous le compas superieur, portee par lui jusqu'au genou."""
    return ruban([ph(.05, .95, .50), ph(.10, 1.4, .55), ph(.22, 2.0, .46), ph(.40, 2.7, .40), ph(.55, 3.4, .42), ph(.50, 3.8, .50), ph(.26, 3.9, .60), ph(.08, 3.85, .72)])


def tresse_bas():
    """Suite de la tresse derriere le compas inferieur : elle sort au bord droit dans son manchon noir, sous le collier, puis fait une boucle vers la tete de fourche."""
    P = [pb(-.12, 3.86, -.63), pb(-.55, 3.62, -.50), pb(-1.10, 3.28, -.40), pb(-1.46, 2.98, -.20), pb(-1.44, 2.62, -.30), pb(-1.05, 2.25, -.62), pb(-.45, 1.92, -.86), pb(-.05, 1.62, -.92), pb(.04, 1.35, -.78)]
    return ruban(P) + balaye(souple([pb(-1.33, 3.11, -.28), pb(-1.47, 2.95, -.19), pb(-1.46, 2.70, -.25)], .15), .098, 8, "caoutchouc_noir")


''')
coupe("def colliers_haut():", "_A = [((0, 0)", '''def colliers_haut():
    """Collier translucide autour du bras gauche du compas superieur : grosse tete ronde devant, bout qui pend [P]."""
    M = MH @ bride((1.24, 3.0, 0), (-.34, 1.0, 0)); q = [(.17, -.36), (0, -.40), (-.17, -.36), (-.21, 0), (-.17, .36), (0, .40), (.17, .36), (.20, 0)]             # y de la bride vers -X
    tete = revolution([(0, 0), (0, .10), (.05, .145), (.13, .135), (.18, .07), (.19, 0)], 10, "teflon", seuil=60).T(M @ repere((0, -.20, -.02), (0, -1.0, .15), UX))
    return lien(M, q, .13) + tete + balaye(souple([(0.02, -.31, .06), (.03, -.33, .22), (.02, -.30, .42)], .18), 1.0, 6, "teflon", aplat=(.055, .02, (1.0, 0, 0))).T(M)


def colliers_bas():
    """Collier translucide du compas inferieur : il passe par le trou de l'ame, recouvre le bord droit et serre la tresse derriere ; son bout large remonte le long du bord [P]."""
    M = MB @ bride((-1.27, 3.03, 0), (.10, 1.0, 0)); b = lambda x, w: (-(x + 1.27), w)                                                     # (x, w) du compas -> plan de la boucle
    q = [b(-.55, .02), b(-.58, .15), b(-.86, .19), b(-1.05, .30), b(-1.24, .345), b(-1.44, .28), b(-1.60, .05), b(-1.58, -.25), b(-1.40, -.36), b(-.95, -.34), b(-.58, -.24), b(-.54, -.12)]
    bout = balaye(souple([(-.03, .27, .17), (.18, .20, .235), (.40, .115, .25), (.60, .04, .235)], .2), 1.0, 6, "teflon", aplat=(.115, .02, (0, .55, .83)))
    return lien(M, q, .17) + bout.T(M)


''')
r('return somme([graisseur((M @', 'return somme([graisseur((M @')
r('colliers_haut() + graisseurs(True)', 'colliers_haut()'); r('"Collier translucide et graisseurs du compas supérieur"', '"Collier translucide du compas supérieur, qui tient la tresse"')
# ecrou d'essieu allege
r('], YE, ZE, 36, "alu_brut", ferme=True).T(K.T2H), "BAS_ECROU_ESSIEU")', '], YE, ZE, 30, "alu_brut", ferme=True).T(K.T2H), "BAS_ECROU_ESSIEU")')
r('(-.695, .28), (.645, .28), (.645, .445), (.655, .46), (.72, .46), (.73, .445), (.735, .445), (.745, .46), (.81, .46), (.82, .445), (.82, .33), (1.10, .31), (1.10, 0)]', '(-.695, .28), (.645, .28), (.645, .455), (.722, .455), (.728, .435), (.737, .435), (.743, .455), (.82, .455), (.82, .33), (1.10, .31), (1.10, 0)]')
open(p, "w", encoding="utf-8").write(s); print("ok")
