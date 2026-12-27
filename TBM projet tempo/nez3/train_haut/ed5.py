# Constat 11 : nez gaufre et lames ivoire ; dernieres cotes des durites
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/nez3/train_haut/src/"
def lit(f): return open(S + f, encoding="utf-8", newline="").read()
def ecrit(f, t): open(S + f, "w", encoding="utf-8", newline="").write(t)
def rempl(f, L):
    t = lit(f)
    for a, b in L:
        n = t.count(a); assert n == 1, (f, n, a[:100]); t = t.replace(a, b)
    ecrit(f, t); print(f, len(L))
rempl("pieces_train_verin.py", [("(-6.91, -18.85, -75.95), (-6.93, -19.73, -75.80)]", "(-6.91, -18.85, -75.80), (-6.93, -19.73, -75.57)]"), ("A_CADRE = -75.32 ", "A_CADRE = -75.11 ")])
rempl("pieces_train_trappes.py", [
 ("    # nid d'abeilles qui marque toute la rampe avant, onglets compris : files de cuvettes paralleles a la crete, au pas de 0,31, decalees d'une demi-maille d'une file a l'autre [P]\n",
  "    # gaufrage mou de la rampe avant : vagues couchees dans la largeur de la porte, au pas moyen de 0,35, festonnees et inegales, marge plate de 0,2 du cote du bord avant ; releve sur la photo d'un 960 (3l95vt), hauteur des vagues estimee [P] [E]\n"),
 ("pas = .3125; rh = pas / math.sqrt(3); pas_s = 1.5 * rh; pts, nt = [], len(tour)          # maille hexagonale de 5/16 de pouce", "pas = .35; pts, nt = [], len(tour)"),
 ("""    for j in range(15):
        for m in range(3):                                                                            # une cuvette : le fond, six cols a mi-hauteur vers ses voisines, six coins au niveau de la rampe ; profondeur inegale d'une maille a l'autre
            sc, uc = sl / 2 + (m - 1) * pas_s, C2[:, 1].min() + .10 + (j + .5 * (m % 2)) * pas; d_ = CREUX * (1 - .28 * ((2 * m + 3 * j + (j // 3) * m + 3 * (c > 0)) % 5) / 4); dirs = [(math.cos(t), math.sin(t)) for t in np.radians(range(0, 360, 30))]
            point(sc, uc, d_); [point(sc + .56 * rh * p, uc + .56 * rh * q, (.60 if abs(p) > .1 else .36) * d_) for p, q in dirs[1::2]]; [point(sc + rh * p, uc + rh * q, 0.0) for p, q in dirs[::2]]
""", """    for j in range(int((C2[:, 1].max() - C2[:, 1].min()) / pas) + 1):
        h1, h2, h3 = (math.sin(12.9 * j + 4.1 * k + 2.3 * (c > 0)) for k in (1, 2, 3))              # hasard fige : hauteur, decalage et festons propres a chaque vague
        for m in range(10):                                                                           # d'un bord a l'autre de la rampe ; quatre files par vague : crete, flanc, creux, flanc
            x = MARGE_G + (sl - .045 - MARGE_G) * m / 9; w = min(1.0, .15 + m / 2.2) * (1 + .20 * h1) * (.74 + .26 * math.cos(2 * math.pi * x / .29 + 2.2 * h3)); y = C2[:, 1].min() + .06 + (j + .10 * h2) * pas + .036 * math.sin(2 * math.pi * x / .235 + 1.7 * h1) + .03 * math.sin(2 * math.pi * x / .62 + 3 * h2)
            for n, q in enumerate((-1.0, 0.0, .85, 0.0)): point(x, y + n * pas / 4, VAGUE * w * q)
"""),
 ("""    S_ = lambda u1, h, z: [(.93, .12, z), (.93, .143 + h, z), (.965, .143 + h, z), (.58 * u1 + .42 * .965, .143 + .62 * h, z), (u1, .1425, z), (u1, .12, z)]
    A(voile([S_(1.05, .004, -.030), S_(1.26, .016, -.075), S_(1.235, .026, -.36), S_(1.17, .028, -1.0), S_(1.145, .028, -2.20), S_(1.08, .018, -2.44), S_(1.00, .004, -2.54)], "mastic_creme"), A0, "UVD")          # cordon creme lisse au pied de la lame, plus large contre le crochet [P]
    A(balaye(np.array([(1.155, .149, -.10), (1.135, .154, -.40), (1.098, .1555, -1.0), (1.085, .1555, -2.20)]), .008, 4, "mastic_noir"), A0, "UVD")
""", """    # trois lames ivoire minces en eventail, prises sous le chant de la lame blanche : bord libre (z, u, v) releve sur la photo d'un 960 (3l95vt) d'apres les trois boulons dores [P] ; epaisseur et racine cachee estimees [E]
    for (u0, v0), e, B in (((.945, .128), .020, [(-.07, .99, .134), (-.36, 1.06, .148), (-.68, 1.13, .160), (-1.40, 1.135, .166), (-2.28, 1.12, .160), (-2.48, 1.04, .144)]),
                           ((.90, .088), .016, [(-.07, 1.00, .098), (-.36, 1.05, .118), (-.62, 1.12, .136), (-1.0, 1.21, .158), (-1.50, 1.28, .196), (-1.86, 1.23, .168), (-2.05, 1.08, .118)]),
                           ((.90, .062), .014, [(-.07, 1.01, .066), (-.36, 1.10, .078), (-.60, 1.21, .088), (-1.0, 1.36, .104), (-1.24, 1.45, .128), (-1.36, 1.30, .136), (-1.44, 1.10, .080)])):
        A(voile([[(u0, v0, z), (u0, v0 + e, z), (.5 * (u0 + u), .42 * v0 + .58 * v + e, z), (u, v + e * .8, z), (u, v, z), (.5 * (u0 + u), .42 * v0 + .58 * v, z)] for z, u, v in B], "blanc_creme"), A0, "UVD")
""")])
t = lit("pieces_train_trappes.py"); i = t.index("CREUX = .175"); print(t[max(0, i - 200):i + 200])
