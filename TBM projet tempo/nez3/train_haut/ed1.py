# Remplacements exacts, un par un, dans mes sources (constat 2)
import io, sys
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/train_haut/src/"
def lit(f): b = open(S + f, "rb").read(); return b.decode("utf-8"), b"\r\n" in b
def rempl(f, L):
    t, crlf = lit(f); t = t.replace("\r\n", "\n")
    for a, b in L:
        n = t.count(a); assert n == 1, (f, n, a[:90]); t = t.replace(a, b)
    open(S + f, "wb").write((t.replace("\n", "\r\n") if crlf else t).encode("utf-8")); print(f, len(L), "remplacements", "CRLF" if crlf else "LF")
V = "pieces_train_verin.py"; t, _ = lit(V); t = t.replace("\r\n", "\n")
a0 = t.index("V_AX, W1, W2, W3 = VT - .04"); a1 = t.index("L_AXE = .70"); a2 = t.index("\n", a1) + 1
neuf = '''XB2, XB3 = -.21, .09                                # places en x des deux vis dorees basses, depuis le milieu du palier [F]


def platine():
    """Palier gauche de l'arbre des trappes (repere MP, axes de l'avion) : corps rond qui tient la rotule, oreille, puis console en equerre qui descend devant la grosse gaine rouge. Vu de face, c'est la seule bande noire
    presque verticale de la photo du 960 : x 3,58 a 4,22 a la hauteur de l'arbre, 3,82 a 4,46 plus bas, ressaut du cote exterieur [F]. Sa profondeur et son dos, caches, sont estimes [E]."""
    c = lambda L, R: adouci(L, R, 24)
    corps = prisme(enveloppe([(0, 0, .61), (-.62, .44, .16), (-.62, -.16, .16)], 26), PYZ, -.32, .32, .045); oreille = prisme(enveloppe([(-1.10, .08, .30), (-.35, .15, .42)], 20), PYZ, -.08, .40, .035)
    ame = prisme(c([(-.02, -.34), (-.02, .20), (-.42, .50), (-2.92, .50), (-2.92, .02), (-1.30, -.40)], [.16, .16, .20, .06, .30, .30]), PYZ, .36, .56, .035)
    aile = prisme(c([(-.08, -.98), (.56, -.98), (.56, -2.92), (-.08, -2.92)], [.14, .02, .02, .22]), I4, .33, .50, .035); return union(union(corps, oreille, r=.10), union(ame, aile, cylindre((XB3, -2.40, .40), (XB3, -2.40, .56), .30, .02), r=.09), r=.10)


def trous_platine():
    """Logement borgne de la rotule, ouvert du cote de la jambe."""
    return [((-1, 0, 0), (.27, 0, 0), .455, 18)]


BRAS = [(3.86, -14.95, -69.80), (3.74, -14.30, -69.78), (3.40, -13.30, -69.80), (3.02, -12.20, -70.25), (2.90, -11.45, -71.30), (2.90, -11.30, -72.80), (2.90, -11.30, -74.90)]          # tube coude du palier au panneau avant [E]


def bras():
    """Tube noir qui porte le palier : il monte derriere l'ame blanche de la jambe, passe au-dessus de l'arbre et se boulonne sur le panneau de la cloison. Rien ne barre donc la gaine rouge, comme sur la photo du 960 ; trajet [E]."""
    p = balaye(souple([v_(q) for q in BRAS], .55), .185, 10, NOIR_P) + bloc(rect(1.30, 1.00, .16), 0, .13, .025, NOIR_P).T(tra(2.90, -11.30, K_PAN)) + revolution([(.12, 0), (.12, .30), (.22, .20), (.22, 0)], 12, NOIR_P).T(tra(2.90, -11.30, K_PAN))
    return p + somme([vis6(.34, .16, "visserie", 0).T(tra(2.90 + x, -11.30, K_PAN + .13) @ rot("Z", 25 * x)) for x in (-.44, .44)])


K_PAN = -75.00                                      # face avant du panneau qui ferme le haut de l'ouverture de la cloison (module soute)


def platines():
    soin = [((-.32, 0, 0), (.32, 0, 0), .61)]; f = "cadmium_jaune"
    L = [usine(platine(), (-.40, -3.00, -.70), (.62, .70, .72), "ATTACHE_PLATINES_%d" % c, 640, NOIR_P, MP, .045, cote=c, soin=soin, plan=38, trous=trous_platine()) for c in (1, -1)]
    # les trois points dores de la bande noire [F] : vis d'arret de la rotule au milieu du corps, vis couchee de l'oreille, vis du bas sur sa grande rondelle
    p = (vis6(.31, .16, f) + rond(-.03, .04, .20, 12, f)).T(tra(-.11, .08, .635)) + (vis6(.34, .19, f) + rond(-.04, .09, .185, 12, f)).T(repere((-.115, -1.10, .08), (-1, 0, 0), (0, .5, 1)))
    p = p + (vis6(.42, .17, f) + rond(-.02, .06, .275, 14, f)).T(tra(XB3, -2.40, .60) @ rot("Z", 11)); b = bras(); return reunit("ATTACHE_PLATINES", *L, p.T(MP), p.T(MP).T(S4), lisse(b, 40), lisse(b.T(S4), 40))
'''
t = t[:a0] + neuf + t[a2:]
open(S + V, "wb").write(t.encode("utf-8") if not lit(V)[1] else t.replace("\n", "\r\n").encode("utf-8"))
rempl(V, [
 ("MP = repere((4.50, K.ARBRE[1], K.ARBRE[2]), -DA, (1, 0, 0))                                     # platine : origine au centre de la rotule, Z vers l'avant le long de la patte, Y vers le haut\nXT, VT = (float(c) for c in (np.linalg.inv(MP) @ np.r_[A1, 1.0])[:2]); XE = XT + RA + .11       # axe de la patte et face exterieure de l'aile, dans ce repere\n",
  "MP = repere((K.ARBRE_X[1], K.ARBRE[1], K.ARBRE[2]), (0, 0, 1), (1, 0, 0))                       # palier de l'arbre des trappes : origine au centre de la rotule, memes axes que l'avion\n"),
 ("MR = repere(MP[:3, 3], (1, 0, 0), HAUT); MPR = np.linalg.inv(MP) @ repere(MP[:3, 3], np.cross((1, 0, 0), MP[:3, 1]), (1, 0, 0))    # rotule de la platine : axe parallele a x ; MPR : le meme, vu du repere MP\n",
  "MR = repere(MP[:3, 3], (1, 0, 0), HAUT)              # rotule du palier : axe parallele a x\n"),
 ("    q = q.T(MR @ repere((0, 0, 0), (0, 0, 1))); return p + p.T(S4) + q + q.T(S4)", "    q = q.T(MR @ tra(0, 0, -.05)); return p + p.T(S4) + q + q.T(S4)"),
 ('"Paliers noirs de l\'arbre des trappes, leurs vis dorées et leurs bras", "[P] [C] ; bras [E]"', '"Paliers noirs de l\'arbre des trappes, leurs vis dorées et les tubes qui les portent", "[F] gauche ; droite par symétrie, dos et tubes [E]"'),
])
rempl("cotes_train.py", [("ARBRE_X = (-4.35, 4.6)                            # bouts de l'arbre, sur paliers a rotule", "ARBRE_X = (-3.90, 3.90)                           # milieu des paliers de l'arbre, dans la bande noire de la photo du 960 (28kemb) [F] ; droite par symetrie [E]")])
T = "pieces_train_trappes.py"
rempl(T, [
 ('''    p = revolution([(-3.95, 0), (-3.95, K.R_ARBRE), (3.95, K.R_ARBRE), (3.95, 0)], 32, "train_blanc")
    p = p + revolution([(-4.02, 0), (-4.02, .40), (-4.15, .40), (-4.17, .38), (-4.17, 0)], 24, "train_blanc") + revolution([(-4.16, 0), (-4.16, .29), (-4.60, .29), (-4.62, .27), (-4.62, .13), (-4.94, .13), (-4.96, .11), (-4.96, 0)], 16, "acier_poli")
    p = p + revolution([(4.02, 0), (4.02, .40), (4.15, .40), (4.17, .38), (4.17, 0)], 24, "train_blanc") + revolution([(4.16, 0), (4.16, .29), (4.84, .29), (4.86, .27), (4.86, .20), (5.02, .175), (5.02, .145), (5.24, .05), (5.24, 0)], 16, "acier_poli", seuil=30)
    return p.T(M_ARBRE)
''', '''    x = K.ARBRE_X[1]; p = revolution([(.42 - x, 0), (.42 - x, K.R_ARBRE - .02), (.44 - x, K.R_ARBRE), (x - .44, K.R_ARBRE), (x - .42, K.R_ARBRE - .02), (x - .42, 0)], 32, "train_blanc")
    for s in (1, -1): p = p + revolution([(x - .43, 0), (x - .43, .29), (x + .18, .29), (x + .20, .27), (x + .20, 0)], 16, "acier_poli").T(np.diag([1, 1, s, 1.0]))          # tourillons, caches dans les paliers
    return p.T(M_ARBRE)
'''),
])
t, _ = lit(T); t = t.replace("\r\n", "\n"); a0 = t.index('def bouts():\n    """Manchons'); a1 = t.index("def traversant(")
t = t[:a0] + '''def bouts():
    """Bagues d'extremite, contre les paliers. Les petits leviers a fourche et leur douille d'acier bruni de l'arbre T700 (TBM 700) sont absents : ni la photo de face du 960 (28kemb) ni la video d'un 900 (kg2lec) n'en montrent devant la gaine rouge."""
    p = Piece(); x = K.ARBRE_X[1] - .46
    for s in (1, -1): p = p + revolution([(x - .50, .39), (x - .50, .47), (x - .47, .50), (x - .03, .50), (x, .47), (x, .39)], 28, "train_blanc", ferme=True).T(np.diag([1, 1, s, 1.0]))
    return p.T(M_ARBRE)


''' + t[a1:]
open(S + T, "wb").write(t.replace("\n", "\r\n").encode("utf-8") if lit(T)[1] else t.encode("utf-8"))
rempl(T, [
 ('''E_B = np.array([-math.cos(math.radians(20)), math.sin(math.radians(20)), 0]); N_B = np.array([math.sin(math.radians(20)), math.cos(math.radians(20)), 0]); L_B = 1.40; X_B = 3.80          # petits leviers de bout, 20 degres en avant du bras pendant : leur vis de butee repose alors sur l'axe dore des platines (module verin), trappes ouvertes
''', ''),
 ('''    """Boulonnerie de l'arbre : boulons des manchons, vis de butee et douilles d'acier bruni des petits leviers."""
''', '''    """Boulonnerie de l'arbre : boulons des bagues d'extremite, du levier et de la came."""
'''),
 ('''    for s in (1, -1): P += [traversant(s * 3.33, -20, .50), traversant(s * 3.64, 260, .50, "train_blanc", "visserie")]                # l'un suivant le petit levier, l'autre en travers [C]
''', '''    for s in (1, -1): P.append(traversant(s * (K.ARBRE_X[1] - .71), -20, .50))
'''),
 ('"Manchons d\'extrémité de l\'arbre et leurs petits leviers", "[C]"', '"Bagues d\'extrémité de l\'arbre, contre ses paliers", "[E]"'),
 ('"Boulons de l\'arbre, vis de butée et douilles brunies", "[C]"', '"Boulons de l\'arbre : bagues, levier et came", "[C]"'),
])
t, _ = lit(T); t = t.replace("\r\n", "\n"); a0 = t.index("    for s in (1, -1):\n        o = E_B * .76"); a1 = t.index("    return somme(P).T(M_ARBRE)", a0)
t = t[:a0] + t[a1:]; open(S + T, "wb").write(t.replace("\n", "\r\n").encode("utf-8") if lit(T)[1] else t.encode("utf-8"))
U = "pieces_train_soute.py"
rempl(U, [
 ("G_X, G_A, G_R, G_C, G_RC, G_ANG, G_BOUT = 5.00, -72.40,", "G_X, G_A, G_R, G_C, G_RC, G_ANG, G_BOUT = 4.42, -72.40,"),
 ('"[V] ; diamètre et place réduits, embout [E]"', '"[V] ; place en largeur [F], embout [E]"'),
 ('d(cable_gaine().T(tra(0, 0, -.60)), "PUITS_CABLE", "Petit câble clair et son embout, sous la gaine", "[V] ; profondeur et attaches [E]"', 'd(cable_gaine(), "PUITS_CABLE", "Petit câble clair et son embout, au bas de la bouche de la gaine, côté puits", "[V] TBM 900 ; profondeur et attaches [E]"'),
])
t, _ = lit(U); t = t.replace("\r\n", "\n"); a0 = t.index("def cable_gaine():"); a1 = t.index("# ================================================================== paroi arriere : passe-cloison, tuyau d'angle")
t = t[:a0] + '''def cable_gaine():
    """Petit cable clair qui longe le bas de la bouche de la gaine et finit par une bille et un embout [V] (TBM 900) ; il reste derriere la levre, car la photo de face du 960 ne montre rien de clair devant la gaine rouge ; attaches [E]."""
    a = -75.22; P = souple([(6.93, -15.70, -75.12), (6.62, -16.10, a), (6.20, -16.66, a), (5.70, -17.04, a), (5.20, -17.30, a), (4.80, -17.38, a)], .8); p = balaye(P, .055, 6, "cable_blanc"); M = repere((4.77, -17.38, a), (-1, 0, 0))
    p = p + revolution([(-.17, 0), (-.147, .085), (-.085, .147), (0, .17), (.085, .147), (.147, .085), (.17, 0)], 10, VISS, seuil=60).T(M) + revolution([(.10, 0), (.10, .065), (.44, .065), (.44, .17), (1.02, .17), (1.02, 0)], 14, "acier_nu", seuil=40).T(M)
    # patte pliee qui tient l'embout, rivee dans la levre de la gaine
    q = [(4.02, -17.60, -74.12), (4.02, -17.585, -74.70), (4.02, -17.57, -75.02), (4.02, -17.50, -75.10), (4.02, -17.24, -75.11)]; return p + anneaux([[(x + u, y + w * c, z + w * s) for u, w in ((-.17, -.022), (.17, -.022), (.17, .022), (-.17, .022))] for (x, y, z), c, s in zip(q, (1, 1, .9, .5, 0), (0, 0, -.4, -.85, -1))], "alu_brut") + rivet(.09, .05, VISS).T(repere((4.02, -17.575, -74.40), (0, 1, 0)))


''' + t[a1:]
open(S + U, "wb").write(t.replace("\n", "\r\n").encode("utf-8") if lit(U)[1] else t.encode("utf-8")); print("ok")
