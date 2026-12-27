# deuxieme tour : formes relevees sur les agrandissements z14, z15, z24, z25
p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:100]; s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
def coupe(a, b, t):
    global s
    i = s.index(a); j = s.index(b, i); s = s[:i] + t + s[j:]

# ---- outils
coupe("def bosse(f, a, k, g=0.0):", "def colonne(", '''def _onde(P, k, g):
    x, y, z = (np.asarray(P, float) * k).T
    return np.sin(x + 1.3 * np.sin(.9 * y + g) + g) * np.sin(1.1 * y + .7 * np.sin(1.3 * z + 2 * g) + .5 * g) + .6 * np.sin(1.9 * z + .8 * np.sin(1.7 * x) + 3 * g) * np.sin(2.1 * x + 1.1 * y + g)


def bosse(f, a, k, g=0.0):
    """Surface irreguliere, posee a la spatule : f deplacee de a pouces environ, k = frequence (radians par pouce), g = graine."""
    return lambda P: f(P) - a * _onde(P, k, g)


def mastic(f, lo, hi, nom, triangles, pas=.03, **k):
    """Mastic noir : normales lisses, sans arete vive."""
    return fonderie(f, lo, hi, nom, triangles, "mastic_noir", pas=pas, vif=.002, nettes=False, **k)


def froisse(p, a, k, g, fixe=None):
    """Deplace les sommets d'une revolution par la meme onde (cordons de joint)."""
    n = p.v - (p.v * [0, 1, 0]); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); w = _onde(p.v, k, g)[:, None]; m = np.ones(len(p.v)) if fixe is None else (~fixe(p.v)).astype(float); p.v = p.v + (n * w * a + np.array([0, 1.0, 0]) * a * .8 * _onde(p.v, k * 1.1, g + 2)[:, None]) * m[:, None]; return p


''')

# ---- tube tournant
r('revy(P, 32, "alu_brut", ferme=True, fins=fins).T(K.T2H), "tube")', 'revy(P, 28, "alu_brut", ferme=True, fins=fins).T(K.T2H), "tube")')
r('objet(tige(-2, 2, .25, 12, "alu_brut")', 'objet(tige(-2, 2, .25, 10, "alu_brut")')

# ---- collier
coupe("def champ_collier():", "def index():", '''def champ_collier():
    """Collier, bride cachee dans la jupe, patte avant du compas superieur : bloc central, epaules courbes, bouts de barillet."""
    f = union(cylindre((0, Y0C, 0), (0, Y1C + .1, 0), R_COLLIER, .05), tourne([(13.98, 0), (13.98, 1.90), (14.02, 1.94), (14.10, 1.94), (14.13, 1.87), (14.27, 1.87), (14.30, 1.94), (14.38, 1.94), (14.42, 1.90), (14.42, 0)], AXEY))
    haut, av = YH + .82, ZH + .88                                                                                                     # dessus de la patte sous la jupe ; face avant [C]
    c = adouci([(haut, .5), (haut, av), (YH - .23, av), (YH - .72, ZH + .29), (YH - .72, .5)], [0, .06, .30, .30, 0], 15)
    patte = prisme(c, PYZ, -.79, .79, .035); baril = cylindre((-1.05, YH, ZH), (1.05, YH, ZH), .655, .035)
    face = adouci([(-1.05, YH - .50), (1.05, YH - .50), (1.05, haut - .03), (-1.05, haut - .03)], [.05, .05, .30, .30], 12)            # epaules vues de face : grand rayon en haut
    prof = adouci([(YH - .60, .4), (haut - .03, .4), (haut - .03, ZH + .30), (YH + .35, ZH + .655), (YH - .20, ZH + .655), (YH - .60, ZH + .1)], [0, 0, .35, .2, .2, .1], 15)
    ailes = inter(prisme(face, np.eye(4), .3, 3.0, .02), prisme(prof, PYZ, -1.2, 1.2, .02), r=.05)
    p = union(union(patte, ailes, r=.045), baril, r=.05); return union(f, p, r=.20)


def collier():
    f = champ_collier()
    f = moins(f, cylindre((0, 10, 0), (0, 16, 0), 1.05, 0), cylindre((0, 10, 0), (0, Y0C + .18, 0), 1.345, 0), r=.012)
    f = moins(f, cylindre((-3, YH, ZH), (3, YH, ZH), R_AXE + .012, 0))
    for s in (1, -1):                                                                                                                  # deux fentes de la clef centrale, remplies de mastic
        f = moins(f, pave(repere((s * .395, 13.6, ZH + .88), UZ, UX), .225, 1.62, .24, .02), r=.015)
    f = moins(f, cylindre((0, Y_BOULON_COL, -R_COLLIER + .05), (0, Y_BOULON_COL, -2), .30, 0), r=.012)                                    # lamage du boulon arriere
    return fonderie(f, (-1.98, 12.25, -1.98), (1.98, 14.45, 3.08), "BAS_COLLIER", 4000)


''')
r('X_PIED = (1.21, 1.90)                             # |X| des pieds des compas [P]', 'X_PIED = (1.21, 1.90)                             # |X| des pieds des compas [P]\nY_BOULON_COL = 13.0                               # boulon a tete ronde fendue, a l\'arriere du collier [P]')
coupe("def index():", "def joint_noir():", '''def index():
    """Butee mobile : bloc blanc, dessus et haut de la face avant peints en rouge. Haut lu a 14,94 sur la photo de face du TBM 960 (cotes : 15,25)."""
    x, z0, z1, y0, y1 = .315, 2.36, 2.97, 13.95, 14.96; c = rect(2 * x, z1 - z0, .035, 0, -(z0 + z1) / 2, 45)
    return colonne(c, [(y0, 0), (y1 - .56, 0), (y1 - .03, 0), (y1, .03)], ["train_blanc", "rouge_vif", "rouge_vif"]).T(AXEY)


''')
coupe("def joint_noir():", "def piston():", '''def joint_noir():
    """Joint racleur sous le collier : mastic noir irregulier au ras du bord, levre claire contre le tube chrome."""
    a = revy([(12.44, 1.325), (12.31, 1.325), (12.255, 1.27), (12.20, 1.17), (12.195, 1.07), (12.25, 1.0), (12.44, 1.0)], 36, "mastic_noir", ferme=True)
    a = froisse(a, .013, 7.5, .4, lambda v: v[:, 1] > 12.4); b = froisse(revy([(12.40, .985), (12.235, .985), (12.215, .965), (12.23, RT + .012), (12.40, RT + .012)], 32, "mastic_creme", ferme=True), .004, 6, 1.0, lambda v: v[:, 1] > 12.38)
    return a + b


''')
coupe("def piston():", "# ================================================================== 4 et 5. compas", '''def piston():
    """Tube chrome de l'amortisseur ; son fond clair affleure sous la tete de fourche."""
    y0, y1 = K.PISTON_Y; P = [(Y0F - .005, 0), (Y0F - .005, .47), (Y0F + .03, .51), (y0, .51), (y0, RT), (y1 - .03, RT), (y1, RT - .03), (y1, 0)]
    return revy(P, 48, "chrome", fins=["alu_brut"] * 4 + ["chrome"] * 3)


''')

# ---- compas
r('OEIL_B, OEIL_H = (-.65, -.17), (.02, .53)', 'OEIL_B, OEIL_H = (-.64, -.12), (.05, .585)')
coupe("def forge(", "def compas(haut):", '''def forge(L, oeil, col, gauche, e, trou=False, pave_=False):
    """Champ du forgeage commun aux deux branches, decrit pour l'inferieure (la superieure est la meme piece retournee d'un demi-tour autour de s) : plaque en A a bords releves des deux cotes, section en I.
    L : entraxe ; oeil : bouts de l'oeil du genou ; col : bord vertical du col ; gauche : x du bord oblique a s = 4,42 ; e : demi-epaisseur courante des bords."""
    k = (gauche + 1.885) / 2.95; g = lambda s: gauche + k * (s - 4.42); D = 3.49                                                      # bord gauche presque droit ; diagonale x + s = 3,49
    arche = [(-1.21, .50), (-1.17, .78), (-1.05, .95), (-.85, 1.10), (-.48, 1.26), (-.10, 1.36), (.27, 1.37), (.65, 1.27), (.90, 1.13), (1.09, .96), (1.17, .80), (1.21, .50)]
    E = [(X_PIED[1], -.30), (1.94, 1.55), (col, D - col), (col, 5.2), (g(5.2), 5.2), (-1.885, 1.47), (-X_PIED[1], -.30), (-X_PIED[0], -.30)] + arche + [(X_PIED[0], -.30)]
    RE = [0, 1.3, .40, 0, 0, .7, 0, 0] + [.12] * len(arche) + [0]; ext = fd._polygone(adouci(E, RE, 15))
    d = .29; pc = col - .235; Q = [(pc, 4.26), (pc, D - d - pc), (1.56, 1.64), (1.56, 1.05), (1.34, 1.23), (1.02, 1.39), (.64, 1.62), (.10, 1.73), (-.48, 1.63), (-.92, 1.37), (-1.40, 1.12), (-1.66, 1.03), (g(1.6) + .27, 1.60), (g(4.26) + .29, 4.26)]
    poche = fd._polygone(adouci(Q, [.12, .30, .26, .18, .3, .3, .4, .4, .4, .3, .2, .20, .5, .12], 15)); tan = math.tan(math.radians(13.0)); am = .10

    def corps(P):
        x, s, w = P.T; a = np.abs(w); G = np.stack([x, s], 1); h = np.interp(s, [.7, 1.1, 1.9, 2.6, 6], [e + .075, e + .07, e + .03, e, e]); m = np.clip((a - .065) / .03, 0, 1)
        lat = (ext(G) + tan * np.maximum(a - .08, 0) + .024 * m * m * (3 - 2 * m)) / math.hypot(1, tan); dalle = fd._i2(lat, a - h, .06)     # ceinture de bavure en relief, puis depouille
        return fd._i2(dalle, -fd._i2(poche(G), am - a, .21), .06)                                                                       # la poche existe des deux cotes de l'ame
    f = corps; x0, x1 = X_PIED; xm = (x0 + x1) / 2
    for c in (1, -1):                                                                                                                  # pieds : bossage rond, une pastille plate de chaque cote
        bos = union(cylindre((c * x0, 0, 0), (c * x1, 0, 0), .475, .045), cylindre((c * x0, 0, -.12), (c * x1, 0, -.12), .585, .045), r=.05)
        f = union(f, bos, r=.14); f = union(f, cylindre((c * xm, .07, .05), (c * xm, .07, .445), .322, .012), r=.035); f = union(f, cylindre((c * xm, -.02, -.1), (c * xm, -.02, -.73), .30, .015), r=.12)
    ox = (oeil[0] + oeil[1]) / 2; f = union(f, cylindre((oeil[0], L, 0), (oeil[1], L, 0), R_OEIL, .03), r=.06)
    f = union(f, prisme(rect(oeil[1] - oeil[0] + .02, 1.0, .16, ox, 4.86, 15), np.eye(4), -.365, .365, .025), r=.05)                   # languette plate sous l'oeil, sur les deux faces
    if pave_:
        f = union(f, prisme(rect(1.02, .66, .06, -.485, 2.26, 15), np.eye(4), .04, .152, .015, .55), r=.02)
    for a, b in ((-3.0, oeil[0]), (oeil[1], 3.0)):                                                                                     # degagement autour du boulon du genou et de l'oeil de l'autre branche
        f = moins(f, cylindre((a, L, 0), (b, L, 0), .60, 0), r=.02)
    f = moins(f, cylindre((-3, 0, 0), (3, 0, 0), R_AXE + .012, 0), cylindre((-3, L, 0), (3, L, 0), .30, 0))
    for c in (1, -1):
        f = moins(f, cylindre((c * (x1 - .055), 0, 0), (c * 3, 0, 0), .50, 0), r=.012)                                                 # chambrage du bout de l'axe
    if trou:
        f = moins(union(f, cylindre((-.56, 2.93, 0), (-.56, 2.93, .125), .21, .015), r=.02), cylindre((-.56, 2.93, -1), (-.56, 2.93, 1), .055, 0))
    return f


def champ_bas(): return forge(LB, OEIL_B, -.035, -.93, .265, trou=True, pave_=True)


def champ_haut():
    m = forge(LH, (-OEIL_H[1], -OEIL_H[0]), -.01, -.88, .29); f = lambda P: m(P * [-1.0, 1.0, -1.0])                                     # demi-tour autour de s : grandes pastilles dessus, petites dessous
    c = enveloppe([(-.05, .05, .42), (.34, .87, .29)], 28); o = prisme(c, PYZ, 1.47, X_PIED[1], .035)                                    # oreille percee sous le pivot gauche seulement [P] [V]
    f = union(f, o, r=.12); f = moins(f, cylindre((1, .34, .89), (3, .34, .89), .105, 0), r=.012); f = moins(f, cylindre((-3, 0, 0), (3, 0, 0), R_AXE + .012, 0)); return moins(f, cylindre((X_PIED[1] - .055, 0, 0), (3, 0, 0), .50, 0), r=.012)


''')
r('(1.97, LH + .58, 1.08), "BAS_COMPAS_HAUT", 4300', '(1.97, LH + .58, 1.22), "BAS_COMPAS_HAUT", 4200'); r('(1.97, LB + .58, .56), "BAS_COMPAS_BAS", 4300', '(1.97, LB + .58, .56), "BAS_COMPAS_BAS", 4200')

# ---- boulons
coupe("def axe_pivot(", "# ================================================================== 7. demi-fourche", '''def axe_pivot(y, z, x0, x1, xi):
    """Axe creux d'un pivot, rondelles d'acier et joints noirs entre les pieds et la piece centrale (demi-largeur xi)."""
    a = revx([(x0, R_AXE_INT), (x0, R_AXE - .025), (x0 + .025, R_AXE), (x1 - .025, R_AXE), (x1, R_AXE - .025), (x1, R_AXE_INT)], y, z, 24, "acier_nu", ferme=True)
    for c in (1, -1):
        b0, b1 = xi + .012, X_PIED[0] - .012; m = b0 + .45 * (b1 - b0)
        a = a + revx([(c * b0, R_AXE + .01), (c * b0, .555), (c * m, .555), (c * m, R_AXE + .01)][::c], y, z, 28, "acier_nu", ferme=True)
        j = revx([(c * (m + .004), R_AXE + .01), (c * (m + .004), .575), (c * (b1 - .012), .585), (c * b1, .54), (c * b1, R_AXE + .01)][::c], y, z, 28, "mastic_noir", ferme=True); d = j.v - [0, y, z]; R = np.hypot(d[:, 1], d[:, 2]); w = 1 + np.where(R > .5, .016 * _onde(j.v, 9.0, c + y), 0); j.v = j.v * [1, 0, 0] + np.stack([0 * R, y + d[:, 1] * w, z + d[:, 2] * w], 1); a = a + j
    return a


def ecrou6(plat, h, fin, n=6):
    """Six pans plein, ferme, arete haute cassee."""
    R = plat / math.sqrt(3); return colonne([polaire(R, 60 * i) for i in range(n)], [(0, 0), (h - .04, 0), (h, .04)], [fin] * 2)


def tirant(y, z, x0, x1):
    """Boulon qui traverse l'axe creux : tete six pans d'un cote, ecrou de l'autre, au fond du trou."""
    p = Piece()
    for x, c in ((x0, -1.0), (x1, 1.0)):
        M = repere((x, y, z), (c, 0, 0), UY); p = p + tige(-.16, -.09, R_AXE_INT + .006, 18, "acier_phosphate").T(M) + ecrou6(.46, .16, "cadmium_jaune").T(M @ tra(0, 0, -.095)) + tige(.05, .14, .13, 10, "acier_nu").T(M)
    return p


def boulon_haut():
    """Axe du compas superieur, et boulon a tete ronde fendue a l'arriere du collier."""
    M = repere((0, Y_BOULON_COL, -R_COLLIER + .045), (0, 0, -1.0), UX); t = revolution([(0, 0), (0, .275), (.055, .275), (.085, .245), (.085, .0)], 20, "acier_phosphate").T(M)
    return axe_pivot(YH, ZH, -1.90, 1.985, 1.05) + tirant(YH, ZH, -1.62, 1.72) + t + bloc(rect(.45, .05, .01), .075, .092, .0, "noir_satin").T(M)


def boulon_bas(): return axe_pivot(YB, ZB, -1.90, 1.94, 1.10) + tirant(YB, ZB, -1.62, 1.66)


def boulon_genou():
    """Boulon commun : tete ronde a droite, bague entre les deux yeux, rondelles et ecrou a gauche sous le mastic."""
    p = revx([(-.86, 0), (-.86, .40), (-.835, .43), (-.745, .43), (-.745, .475), (-.695, .475), (-.695, .28), (.645, .28), (.645, .445), (.655, .46), (.72, .46), (.73, .445), (.735, .445), (.745, .46), (.81, .46), (.82, .445), (.82, .33), (1.10, .31), (1.10, 0)], YG, ZG, 28, "acier_nu", seuil=20)
    return p + revx([(-.088, .285), (-.088, .475), (.022, .475), (.022, .285)], YG, ZG, 28, "acier_nu", ferme=True)


''')

# ---- fourche
r('X0M, X1M = K.MOYEU["entretoise_x"][0] - .03,', 'X0M, X1M = K.MOYEU["entretoise_x"][0] + .03,')
r('moyeu long de 2,74', 'moyeu long de 2,68')
r('XB = K.FOURCHE["bras_x"] + .15;', 'XB = K.FOURCHE["bras_x"] + .19;')
r('(2.42, 8.80, 0), (3.03, 8.47, .0), (3.42, 8.08, .01), (3.66, 7.68, .02), (3.82, 7.22, .03)', '(2.44, 8.80, 0), (3.06, 8.48, .0), (3.46, 8.09, .01), (3.70, 7.69, .02), (3.86, 7.23, .03)')
r('BOULON_AR = (-.18, 8.92)', 'BOULON_AR = (0.0, 8.92) ')
r('''    f = union(tete, prisme(nez, PYZ, -1.10, 1.10, .05), r=.17)''', '''    bec = prisme(enveloppe([(0, 0, R_TETE - .01), (1.42, 0, .33)], 40), AXEY, Y0F, Y0F + .45, .06)                                       # la face du dessous finit en pointe sous le bras [P]
    f = union(union(tete, bec, r=.04), prisme(nez, PYZ, -1.10, 1.10, .05), r=.20)
    A = [math.radians(q) for q in np.linspace(-52, 52, 9)]; f = moins(f, boudin([(1.53 * math.sin(q), 8.075, 1.53 * math.cos(q)) for q in A], [.185] * 9, (UZ, .55)), r=.07)     # gorge sous le nez : le bas de la tete ressort en levre [P]''')
r('"BAS_FOURCHE", 7200, pas=.05, zones=[(fond, "alu_brut")]', '"BAS_FOURCHE", 7000, pas=.05, zones=[(fond, "fonte_grise")]')
r('''+ six_pans(.40, .17, fin="acier_phosphate", z0=.045).T(M @ rot("Z", 12))''', '''+ ecrou6(.40, .17, "acier_phosphate").T(M @ tra(0, 0, .045) @ rot("Z", 12))''')

# ---- essieu : pieces plus sobres
r('(b - .10, .47)], YE, ZE, 32, "acier_nu", ferme=True)', '(b - .10, .47)], YE, ZE, 28, "acier_nu", ferme=True)')
r('(e, .965), (e, ri)], YE, ZE, 32, "or_verin", ferme=True)', '(e, .965), (e, ri)], YE, ZE, 28, "or_verin", ferme=True)')
r('[(-1.925, ri), (-1.925, .84), (-1.945, .86), (-2.05, .86), (-2.06, .83), (-2.085, .83), (-2.09, .975), (-2.105, .99), (a + .02, .99), (a, .97), (a, .89), (a + .02, .87), (a + .20, .87), (a + .22, .86), (a + .22, .70), (a + .17, .69), (a + .17, ri)], YE, ZE, 40,',
  '[(-1.925, ri), (-1.925, .85), (-2.06, .85), (-2.075, .82), (-2.09, .975), (-2.105, .99), (a + .02, .99), (a, .97), (a, .88), (a + .21, .87), (a + .21, .70), (a + .17, .69), (a + .17, ri)], YE, ZE, 36,')
r('six_pans(.20, .05, fin="visserie", z0=.95)', 'ecrou6(.20, .05, "visserie").T(tra(0, 0, .945))')

# ---- mastic
coupe("def mastic_collier():", "# ================================================================== 9. tresse de masse", '''def mastic_collier():
    """Mastic noir du groupe tournant : dome plisse sur le boulon de l'index, cordons des deux fentes, bourrelet au bout gauche de l'axe."""
    e = lambda P: (np.linalg.norm((P - [0.01, 13.735, 3.09]) / [.365, .295, .33], axis=1) - 1) * .30
    dome = bosse(inter(e, plan((0, 0, 2.98), (0, 0, -1)), r=.02), .017, 7.5, .7); L = [dome]
    for c in (1, -1): L.append(bosse(pave(repere((c * .395, 13.45, 2.985), UZ, UX), .235, 1.16, .13, .03), .012, 11.0, 1.1 + c))
    bout = bosse(moins(cylindre((1.86, YH, ZH), (1.97, YH, ZH), .485, .03), cylindre((1.5, YH, ZH), (2.2, YH, ZH), R_AXE - .012, 0), r=.01), .010, 8.0, .3)
    return mastic(union(*L, bout, r=.03), (-.62, 12.6, 1.55), (2.05, 14.4, 3.5), "BAS_MASTIC_COLLIER", 1400)


def mastic_genou():
    """Mastic noir du genou : cone bossele sur l'ecrou, cordons entre les yeux et les rondelles."""
    y, z = YG, ZG
    cone = tourne([(.79, 0), (.79, .425), (.86, .42), (1.02, .36), (1.17, .28), (1.29, .19), (1.345, .10), (1.36, 0)], repere((0, y, z), UX, UY), .0); L = [bosse(cone, .014, 6.0, 1.9)]
    for a, b, q, g in ((-.688, -.632, .55, .2), (-.128, -.084, .545, .9), (.016, .058, .545, 1.6), (.578, .640, .545, 2.4)):
        L.append(moins(bosse(cylindre((a, y, z), (b, y, z), q, .012), .014, 8.0, g), cylindre((-3, y, z), (3, y, z), .42, 0)))
    return mastic(union(*L, r=.0), (-.78, y - .62, z - .62), (1.42, y + .62, z + .62), "BAS_MASTIC_GENOU", 1500, pas=.028)


def mastic_tete():
    """Mastic noir du groupe coulissant : boulon noye dans la fenetre de la tete, anneau du dessous autour du fond clair, coulure du nez, bourrelet au bout gauche de l'axe bas."""
    e = lambda P: (np.linalg.norm((P - [.03, 8.985, 3.06]) / [.335, .285, .33], axis=1) - 1) * .29
    dome = bosse(union(e, cylindre((.03, 8.985, 2.77), (.03, 8.985, 3.05), .27, .02), r=.04), .012, 7.0, .5); cos = bosse(boule((.05, 9.40, 3.0), .105), .02, 12.0, .9)
    an = bosse(tourne([(Y0F + .02, .80), (Y0F - .012, .72), (Y0F + .0, .60), (Y0F + .05, .50), (Y0F + .20, .49), (Y0F + .20, 1.03), (Y0F + .03, 1.03), (Y0F - .008, .94)], AXEY, .0), .016, 7.0, 1.2)
    bout = bosse(moins(cylindre((1.86, YB, ZB), (1.93, YB, ZB), .485, .025), cylindre((1.5, YB, ZB), (2.2, YB, ZB), R_AXE - .012, 0), r=.01), .009, 8.0, 2.3)
    goutte = bosse(boudin([(1.10, 8.62, 3.02), (1.11, 8.45, 2.92), (1.09, 8.33, 2.80)], [.035, .045, .04]), .010, 14.0, .2)
    return mastic(union(dome, cos, an, bout, goutte, r=0), (-1.1, Y0F - .06, -1.1), (2.0, 9.6, 3.5), "BAS_MASTIC_TETE", 1400)


''')

# ---- tresse : passage du genou commun aux deux parties ; colliers larges ; graisseurs hors de la vue de face
coupe("def tresse_haut():", "def tresse_tete():", '''def tresse_haut():
    """Tresse sous le compas superieur, portee par lui jusqu'au genou."""
    return ruban([ph(.05, .95, .50), ph(.10, 1.4, .55), ph(.20, 2.0, .46), ph(.38, 2.7, .40), ph(.50, 3.3, .47), ph(.35, 3.72, .69)])


def tresse_bas():
    """Suite de la tresse derriere le compas inferieur, tenue par un collier passe dans le trou de l'ame, puis boucle vers la tete de fourche."""
    return ruban([pb(.35, 3.84, -.717), pb(.02, 3.55, -.56), pb(-.30, 3.2, -.42), pb(-.50, 2.85, -.36), pb(-.45, 2.40, -.55), pb(-.20, 1.95, -.84), pb(.02, 1.62, -.92), pb(.04, 1.35, -.78)])


''')
coupe("def lien(", "def graisseurs(haut):", '''def lien(M, pts, l=.16, e=.045, fin="teflon"):
    """Collier translucide ferme autour d'un bras, donne par sa section dans le plan (y, z) du repere M."""
    c = [np.array((0.0, *q)) for q in courbe(pts, 4, True)]; c.append(c[0]); return balaye(np.array(c), 1.0, 6, fin, bouts=True, aplat=(l / 2, e / 2, (1.0, 0, 0))).T(M)


def bride(o, t, n=(0, 0, 1.0)):
    """Repere d'un collier : x le long du bras (t), plan de la boucle perpendiculaire."""
    x = norme(np.array(t, float)); z = norme(np.array(n) - (np.array(n) @ x) * x); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, o; return M


def colliers_haut():
    """Collier translucide autour du bras gauche du compas superieur : grosse tete ronde devant, bout qui pend [P]."""
    M = MH @ bride((1.24, 3.0, 0), (-.34, 1.0, 0)); q = [(.17, -.36), (0, -.40), (-.17, -.36), (-.21, 0), (-.17, .36), (0, .40), (.17, .36), (.20, 0)]             # y de la bride vers -X
    tete = revolution([(0, 0), (0, .10), (.05, .135), (.12, .13), (.17, .07), (.18, 0)], 12, "teflon", seuil=60).T(M @ repere((0, -.20, .06), (0, -1.0, .15), UX))
    return lien(M, q, .13) + tete + balaye(souple([(0.02, -.30, .14), (.03, -.33, .30), (.02, -.30, .48)], .12), 1.0, 6, "teflon", aplat=(.055, .02, (1.0, 0, 0))).T(M)


def colliers_bas():
    """Collier translucide du compas inferieur : il passe par le trou de l'ame, recouvre le bord droit et serre la tresse derriere ; sa tete et son bout remontent le long du bord [P]."""
    M = MB @ bride((-1.27, 2.95, 0), (.31, 1.0, 0)); b = lambda x, w: (-(x + 1.27), w)                                                     # (x, w) du compas -> plan de la boucle
    q = [b(-.56, .02), b(-.60, .15), b(-.86, .19), b(-1.05, .30), b(-1.24, .345), b(-1.44, .27), b(-1.50, .05), b(-1.47, -.22), b(-1.28, -.35), b(-.90, -.46), b(-.56, -.45), b(-.52, -.20)]
    bout = balaye(souple([(.02, .245, .10), (.18, .235, .17), (.40, .18, .22), (.62, .10, .20)], .15), 1.0, 6, "teflon", aplat=(.07, .02, (0, .5, .86)))
    return lien(M, q, .17) + bloc(rect(.24, .22, .03), 0, .13, .02, "teflon").T(M @ repere((0, .215, .10), (0, 1.0, .35), UX)) + bout.T(M)


_A = [((0, 0), (.022, 0), (.034, .037), (.078, .037), (.090, 0), (.112, 0), (.068, .13), (.044, .13)), ((.041, .057), (.071, .057), (.056, .105))]
_R = [((0, 0), (.022, 0), (.022, .052), (.045, .052), (.078, 0), (.104, 0), (.068, .056), (.090, .070), (.096, .092), (.088, .117), (.066, .13), (0, .13)), ((.022, .072), (.060, .072), (.073, .083), (.073, .100), (.060, .111), (.022, .111))]
_7 = [((.018, 0), (.042, 0), (.086, .112), (.086, .13), (0, .13), (0, .110), (.060, .110))]


def marque_forge():
    """« AR77 » en relief sur le pave du compas inferieur, lu la tete en bas de l'avion [P]."""
    p = Piece()
    for u, G in ((0, _A), (.125, _R), (.245, _7), (.350, _7)):
        p = p + extrusion([(x + u - .218, y - .065) for x, y in G[0]], -.02, .013, [[(x + u - .218, y - .065) for x, y in h] for h in G[1:]], "train_blanc")
    return p.T(MB @ repere((-.485, 2.26, .152), UZ, (-1.0, 0, 0)))


''')
coupe("def graisseurs(haut):", "# ================================================================== liste des pieces", '''def graisseurs(haut):
    """Graisseurs des axes, au centre des petites pastilles : derriere les pieds du compas inferieur, dessous ceux du superieur [E]."""
    M, w = (MH, 1.0) if haut else (MB, -1.0); xm = sum(X_PIED) / 2; return somme([graisseur((M @ np.array([c * xm, -.02, w * .725, 1.0]))[:3], M[:3, :3] @ np.array([0, 0, w])) for c in (1, -1)])


''')
r('colliers_bas() + graisseurs(False)', 'colliers_bas() + graisseurs(False) + marque_forge()')
r('"Collier translucide et graisseurs du compas inférieur"', '"Collier translucide, graisseurs et marque de forge du compas inférieur"')
r('"Axe creux du compas supérieur et ses entretoises"', '"Axe creux du compas supérieur, ses entretoises, et boulon arrière du collier"')
r('"Tige chromée de l\'amortisseur oléopneumatique"', '"Tige chromée de l\'amortisseur, et son fond visible sous la tête de fourche"')
i = s.index('    dict(nom="bas_ar77"'); j = s.index("]\n", i); s = s[:i] + s[j:]
s = s.replace('_Mb = K.T2H @ MB\n_o = lambda M, p: tuple(float(v) for v in (M @ np.array([*p, 1.0]))[:3])\n_d = lambda M, v: tuple(float(q) for q in M[:3, :3] @ np.array(v, float))\n', '')
open(p, "w", encoding="utf-8").write(s); print("ok")
q = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/dessins_train_bas.py"; t = open(q, encoding="utf-8").read()
i = t.index("def ar77(dossier):"); j = t.index("def dessine(dossier):"); t = t[:i] + t[j:]; t = t.replace("; ar77(dossier)", "").replace(", reference peinte sur le bras, marque de forge du compas inferieur.", ", reference peinte sur le bras.").replace(", ImageFilter", "")
open(q, "w", encoding="utf-8").write(t)
