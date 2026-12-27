# mise a jour du module : 2e version (bobines a deux enroulements, faisceau peigne, selfs, filtre, resistance, budget)
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_interieur.py"
t = open(f, encoding="utf-8").read()


def entre(a, b, neuf):
    global t
    i = t.index(a); j = t.index(b, i); t = t[:i] + neuf + t[j:]


def rem(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:100]); t = t.replace(a, b)


entre("def fil(P, r, n", "def tour_complet", '''def fil(P, r, n, fin, ang=24.0, bouts=True):
    """câble souple : courbe lisse par les points P (mm), un anneau de n sommets chaque fois qu'elle a tourné de ang degrés"""
    return balaye(B.allege(souple(np.asarray(P, float) * m, .10), ang, 5.0), r * m, n, fin, bouts=bouts)


''')
rem('''    k = len(C); V = []; F, U, X = [], [], []; Pr''', '''    k = len(C); fins = list(fins) + [fins[-1]] * (len(niveaux) - len(fins)); V = []; F, U, X = [], [], []; Pr''')
rem('''repris à plusieurs niveaux [(retrait, z)] ; une finition par étage"""''', '''repris à plusieurs niveaux [(retrait, z)] ; une finition par étage, puis celle du dessus"""''')
# ---------------------------------------------------------------- bobines
entre("    # trois bobines : secondaire", "    # bornes du primaire", '''    # trois bobines : enroulement primaire dehors, rainure d'air, tube isolant, secondaire dedans ; ruban isolant au milieu
    BO, IS = "gpu_bobinage", "gpu_isolant"; C = adouci([(-72, -100), (72, -100), (72, 100), (-72, 100)], 34, 30); q = Piece(); zt = zf1 - 15
    N = [(0, zf0 + 4), (0, zf0 + 98), (0, zf0 + 118), (0, zt), (11, zt), (11, zt - 15), (15.5, zt - 15), (15.5, zt + 11), (18.5, zt + 11), (18.5, zt + 3)]
    for c in (SC - PAS_C, SC, SC + PAS_C):
        q = q + anneaux(C, N, [BO, IS, BO, BO, IS, IS, IS, IS, IS, BO], ax(c, 0, LT, HAUT), (False, True))
        P = np.r_[C, C[:1]]; P = np.concatenate([np.linspace(P[i], P[i + 1], max(2, int(math.dist(P[i], P[i + 1]) / 40) + 1))[:-1] for i in range(len(P) - 1)]); P = np.r_[P, P[:1]]
        for z0, z1 in ((N[0][1], N[1][1]), (N[2][1], N[3][1])):
            k = round((z1 - z0) / 7.5)
            for i in range(1, k): ligne([(c + x, z0 + (z1 - z0) * i / k, LT - y) for x, y in P], .035)
    ajoute("INT_TRANSFO_BOBINES", q, "Trois bobines : primaire en fil de cuivre émaillé autour du secondaire, isolants et ruban", (16, 0, 0), "[R] fiche [E] proportions", ouvert=True, densite=1.1)
''')
entre("    p = bo(SC - 146, SC + 146, Z_YOKE - .3", '    ajoute("INT_TRANSFO_BORNES"', '''    zb = Z_YOKE + 10; p = bo(SC - 146, SC + 146, Z_YOKE - .3, zb, l1 + 8, l1 + 43, "ruban_brun", 1.2); borne = rv([(2, 7.5), (8.5, 7.5), (8.5, 0)], 6, "bronze", seuil=20) + rv([(8.4, 3.2), (16, 3.2), (16, 0)], 5, "bronze", seuil=20)
    p = p + seme(borne, [(s, zb, L_BORNE, HAUT) for s in BORNES]) + somme([bo(BORNES[i] - 5, BORNES[i + 1] + 5, zb + .2, zb + 2, L_BORNE - 5, L_BORNE + 5, "cuivre") for i in (0, 2, 4)])
    for i, s in enumerate(BORNES): c = SC + PAS_C * (i // 2 - 1) + (20 if i % 2 else -20); p = p + fil([(c, zt - 6, l1 + 40), (c, zt + 14, l1 + 42), ((c + s) / 2, Z_YOKE - 44, l1 + 42), (s, Z_YOKE - 20, l1 + 38), (s, Z_YOKE - 5, l1 + 32)], 3.2, 6, "gpu_isolant", 30, False)
''')
rem('"Plaque à bornes du primaire 400 V, six goujons et leurs barrettes de couplage"', '"Plaque à bornes du primaire 400 V : six goujons, barrettes de couplage, sorties de bobine sous gaine"')
rem("SECOND = [SC + PAS_C * j + d for j in (-1, 0, 1) for d in (-24, 24)]", "SECOND = [SC + PAS_C * j + d for j in (-1, 0, 1) for d in (-24, 24)]; BORNES, L_BORNE = [SC - 120 + 48 * i for i in range(6)], LT + 80")
# ---------------------------------------------------------------- sortie 28 V
rem("exl([(556, 832), (556, Z_N + 6), (486, Z_N + 6), (486, Z_N), (550, Z_N), (550, 832)], L_N - 20, L_N + 20, CU)", "exl([(494, 800), (500, 800), (500, 816), (556, 816), (556, Z_N + 6), (486, Z_N + 6), (486, Z_N), (550, Z_N), (550, 822), (494, 822)], L_N - 20, L_N + 20, CU)")
rem('bo(541, 545, ZP + .5, ZT - 3, 10, 164, TOLE)', 'bo(541, 545, ZP + .5, ZT - 3, 124, 164, TOLE)')
entre("    p = seme(rv([(0, 34), (108, 34)", '    ajoute("INT_CONDENSATEURS"', '''    pot = lambda n: rv([(0, 34), (109, 34), (111.5, 31.5), (111.5, 0)], n, "silicone_bleu", fins=["silicone_bleu", "silicone_bleu", "plastique_noir"])
    p = seme(pot(22), [(s, ZT - .2, l, HAUT) for s, l in CONDOS if l > 100]) + seme(pot(12), [(s, ZT - .2, l, HAUT) for s, l in CONDOS if l < 100])
''')
entre("    p = p + exl([(318, ZP + 14)", '    ajoute("INT_SELFS"', '''    p = p + exl([(434, ZP + 14), (540, ZP + 14), (540, ZP + 126), (434, ZP + 126)], l - 30, l + 30, "gpu_transfo") + anneaux(C1, [(0, ZP + 36), (0, ZP + 106)], [CU], ax(487, 0, l, HAUT))
    p = p + exl([(318, ZP + 14), (422, ZP + 14), (422, ZP + 122), (318, ZP + 122)], l - 24, l + 24, "gpu_transfo") + somme([anneaux(C2, [(0, ZP + 32), (0, ZP + 104)], ["gpu_bobinage"], ax(s, 0, l, HAUT)) for s in (336, 370, 404)])
    p = p + somme([bo(s - 9, s + 9, ZP + .3, ZP + 14.5, l - 50, l + 62, TOLE) for s in (330, 410, 446, 528)])
''')
# ---------------------------------------------------------------- cables de puissance
entre("    p = fil(PLUS, 8.6, 10", '    for (s, z, l), t in (((S_B', '''    p = fil(PLUS, 8.6, 12, "gaine_noire", 20) + fil(MOINS, 8.6, 12, "gaine_noire", 20)
    for l, s in ((L_P + 96, 34.0), (L_N + 60, -34.0)): p = p + balaye(np.array([(SA - 22, zg, l), (200, zg, l * .55 + s * .45), (110, 788, s), (48, 784, s)]) * m, 8.6 * m, 6, "gaine_noire")
''')
entre("    pe = lambda r: rv(", "    zc = 1318.0; p = pe(8.6)", '''    pe = lambda r: rv([(0, 1.9 * r), (.85 * r, 1.9 * r), (.85 * r, 1.4 * r)], 6, "nickel", seuil=20) + rv([(.8 * r, 1.62 * r), (1.9 * r, 1.62 * r), (2.6 * r, 1.25 * r), (2.6 * r, .97 * r)], 10, "nickel")
''')
rem("q = np.r_[np.array([INC(1080), 1080.0]) + INC_N * 1.5, 190.0]\n    p = p + pe(9).T(ax(*q, (*INC_N, 0)))", "p = p + pe(9).T(ax(*GLAND, (*INC_N, 0)))")
rem("LP = 90.0; ZD = 1088.0                                                            # face du coffret ; axe du rail", "")
rem("# transformateur et redresseur\n", "LP, ZD, Z_GOUL, S_GOUL = 90.0, 1088.0, (1144.0, 1168.0), (1070.0, 1398.0); GLAND = (INC(1098) + 1.5 * INC_N[0], 1098 + 1.5 * INC_N[1], LP + 19)      # coffret de commande : face, axe du rail, goulotte ; presse-étoupe de l'arrivée 400 V\n# transformateur et redresseur\n")
# ---------------------------------------------------------------- commande
rem('p = p + k(20, 134, 4, 18, 15, "vert_vif", 1.5) + k(156, 270, 4, 18, 15, "vert_vif", 1.5) + k(24, 118, 132, 144, 13, N, 1) + somme([k(24 + 24 * i, 43 + 24 * i, 98, 124, 17, Bl if i < 3 else "nylon_bleu", 1) for i in range(5)])', 'p = p + k(20, 134, 4, 18, 15, "vert_vif") + k(156, 270, 4, 18, 15, "vert_vif") + k(24, 118, 132, 144, 13, N) + somme([k(24 + 24 * i, 43 + 24 * i, 98, 124, 17, Bl if i < 3 else "nylon_bleu") for i in range(5)])')
rem('1070, q(ZD + 20) - 14, TOLE)', '1070, 1392, TOLE)')
rem("z0 = 1144.0; s1 = q(1170) - 12; p = exs(", "z0 = Z_GOUL[0]; s1 = S_GOUL[1]; p = exs(")
rem('"[R] ITW 1400, G1 [E] dessin", ouvert=True)', '''"[R] ITW 1400, G1 [E] dessin", ouvert=True)
    # sous le coffret : filtre d'arrivée et résistance de décharge, vissés sur la cloison longitudinale
    l = LD; p = bo(1030, 1112, 736, 872, l - .3, l + 56, "alu_brut", 1.5) + bo(1036, 1106, 871.5, 884, l + 8, l + 44, N) + bo(1036, 1106, 724, 736.5, l + 8, l + 44, N) + bo(1044, 1098, 770, 830, l + 55.8, l + 56.8, "autocollant_blanc")
    p = p + seme(vis(5, simple=True), [(1048 + 15.3 * i, z_, l + 26, d) for i in range(4) for z_, d in ((883.8, HAUT),)]); ajoute("INT_FILTRE_SECTEUR", p, "Filtre antiparasite de l'arrivée 400 V, boîtier d'aluminium", (8, -2, -3), "[E] organe ajouté", ouvert=True)
    z_, l_ = 936.0, l + 34; p = rv([(0, 6), (0, 15), (150, 15), (150, 6)], 14, "vert_fonce" if "vert_fonce" in FINIS else "gris_boitier", ax(1078, z_, l_, ARRIERE, HAUT)) + rv([(-9, 0), (-9, 5), (159, 5), (159, 0)], 6, INOX, ax(1078, z_, l_, ARRIERE, HAUT), seuil=20)
    p = p + somme([exs([(l + .2, z_ - 22), (l + 3, z_ - 22), (l + 3, z_ - 8), (l_ + 6, z_ - 8), (l_ + 6, z_ + 8), (l_ - 6, z_ + 8), (l_ - 6, z_ - 5), (l + .2, z_ - 5)], s, s + 2.5, INOX) for s in (1072.5, 1231)])
    ajoute("INT_RESISTANCE", p, "Résistance de décharge des condensateurs, tube émaillé sur deux pattes", (8, 1, -3), "[R] ITW 1400, R1 [E] dessin", ouvert=True)''')
# ---------------------------------------------------------------- fils
entre("    p = piste([(1070, zc, 30)", '    ajoute("INT_FAISCEAU_PUPITRE"', '''    p = fil([(1068, zc, 30), (1040, zc, 28), (1010, zc, 2), (980, zc, -24), (900, zc, -26), (800, zc - 5, -26), (720, zc, -26), (640, zc - 5, -26), (560, zc, -26), (430, zc - 5, -26), (SA + 18, zc, -26)], 9, 10, "tuyau_annele", 25)
    p = p + somme([bo(s - 8, s + 8, zc - 11, zc + 12, LD + .3, -15.5, "plastique_noir") for s in (400, 560, 720, 880)])
''')
entre("    # arrivée 400 V : câble noir", '    ajoute("INT_FILS_400V"', '''    # arrivée 400 V : du presse-étoupe à la goulotte, quatre fils sur le disjoncteur ; dessous, trois phases peignées le long de la cornière du transformateur
    g = np.array(GLAND); w = np.r_[INC_N, 0]; zg = sum(Z_GOUL) / 2; p = fil([g + w * 22, g + w * 30, (S_GOUL[1] + 14, zg - 8, r + 19), (S_GOUL[1] - 4, zg, r + 19), (S_GOUL[1] - 16, zg, r + 19)], 9, 12, "gaine_noire", 20)
    Q1 = [1076 + 17.75 * (i + .5) for i in range(4)]; C4 = ("ruban_brun", "gaine_noire", "gris_boitier", "nylon_bleu")
    for s, c in zip(Q1, C4): p = p + fil([(s, Z_GOUL[0] + 3, r + 26), (s, Z_GOUL[0] - 7, r + 34), (s, ZD + 38, r + 30)], 2.8, 6, c, 45, False)
    zb = Z_YOKE + 10
    for i, (s, c) in enumerate(zip(Q1, C4[:3])):
        t = BORNES[5 - 2 * i]; o = 7.4 * i; zk = Z_YOKE - 4 - o; lk = L_BORNE + 28.5
        p = p + fil([(s, ZD - 39, r + 34), (s, ZD - 52 - .6 * o, r + 37), (s - 18, ZD - 68 - o, r + 52), (1056 - .5 * o, ZD - 64 - o, 172), (1026, zk - 34, 199), (1000, zk - 8, lk), (972, zk, lk), (t + 40, zk, lk), (t + 14, zk + 1, lk), (t + 2, zk + 9 + .6 * o, lk - 1), (t, zb + 5, lk - 5), (t, zb + 5, L_BORNE + 13)], 3.3, 6, c, 26, False) + bo(t - 5, t + 5, zb + 2.3, zb + 4.2, L_BORNE - 6, L_BORNE + 16, "nickel")
    p = p + somme([bo(s, s + 5, Z_YOKE - 4 - 7.4 * n_ - 4.6, Z_YOKE + .8, L_BORNE + 19.5, L_BORNE + 33.4, "plastique_noir") for s, n_ in ((992, 2), (948, 2), (872, 2)) if s > 900 or n_])
''')
entre('    p = Piece(); C = ("silicone_bleu", "rouge_vif"', '    ajoute("INT_FILS_COMMANDE"', '''    p = Piece(); C = ("silicone_bleu", "rouge_vif", "gaine_noire", "cable_blanc", "silicone_bleu", "rouge_vif"); z0, z1 = Z_GOUL
    for i in range(5):
        for s, c in ((1108 + 20 * i, C[i]), (1244 + 20 * i, C[(i * 5 + 1) % 6])): p = p + fil([(s, z1 - 2, r + 26), (s + 1, z1 + 8, r + 34), (s + 2, z1 + 19, r + 31)], 1.6, 4, c, 50, False)
    for i, s in enumerate((1156, 1174, 1192, 1210, 1232, 1246, 1262, 1276)): p = p + fil([(s, z0 + 2, r + 24), (s, z0 - 6, r + 32), (s, ZD + (39 if s < 1220 else 34), r + 28)], 1.6, 4, C[(i * 2) % 6], 50, False)
    p = p + fil([(S_GOUL[1] - 12, z1 - 3, r + 22), (S_GOUL[1] - 6, z1 + 14, r + 30), (1424, z1 + 26, r + 32), (1438, 1202, r + 30), (1440, 1216, r + 28)], 2.4, 6, "gaine_noire", 32, False)
    p = p + somme([fil([(s, 1112, 137), (s + 2, 1106, 152), (s - 4, 1090, 150), (300 + 6 * i, 1180, 30), (300 + 6 * i, zc - 8, -18)], 1.6, 4, C[i], 40, False) for i, s in enumerate((350, 396))])
''')
# ---------------------------------------------------------------- ventilation
entre("        q = exl(C, l - 3, l, N, [[(s + x, z + y)", '        ajoute("INT_VENTIL_PLATINE_"', '''        q = exl(B.rentre(C, -1), l - 3, l, N, [[(s + x, z + y) for x, y in tour_complet(131, 32)]]) + exl(B.rentre(C, -2), l - 1.5, LG - 1, N, [C])      # platine, et retours vers le flanc
''')
rem('q = rv([(-46, 127.5), (-46, 131), (1, 137), (4, 136), (1.5, 127.5)], 32, FO, ax(s, z, l), ferme=True)', 'q = rv([(-46, 131.5), (.6, 138), (4, 135.5), (1, 127.5), (-46, 127.5)], 36, FO, ax(s, z, l)); q = q')
rem('q = rv([(17, 0), (17, 40), (20, 39), (20, 0)], 16, FO, ax(s, z, l)) + somme([rv([(18.5 + 2 * math.sin(2 * PI * i / 3), R + 2 * math.cos(2 * PI * i / 3)) for i in range(3)], n_, INOX, ax(s, z, l), ferme=True, seuil=70) for R, n_ in ((70, 20), (103, 26))])', 'q = rv([(16, 41), (20, 39.5), (20, 0)], 18, FO, ax(s, z, l)) + somme([rv([(18.5 + 2.2 * math.sin(2 * PI * i / 3), R + 2.2 * math.cos(2 * PI * i / 3)) for i in range(3)], n_, INOX, ax(s, z, l), ferme=True, seuil=70) for R, n_ in ((70, 20), (103, 26))])')
rem("q = q + balaye(np.array(X) * m, 2.4 * m, 4, INOX)", "q = q + balaye(np.array(X) * m, 2.6 * m, 4, INOX, bouts=False)")
entre("        q = q + seme(vis(6, simple=True), [(s + 151 * math.cos", 'ajoute("INT_VENTIL_GRILLE_"', "        ")
rem("F.append((a * k + b, o + a * k + b, o + c * k + d, c * k + d)); U.append([(40 + w, 0), (40 + w, h), (40 + w + e, h), (40 + w + e, 0)]); w += e", "F.append((c * k + d, o + c * k + d, o + a * k + b, a * k + b)); U.append([(40 + w + e, 0), (40 + w + e, h), (40 + w, h), (40 + w, 0)]); w += e")
rem("s1 = 1988.0; n_ = 30;", "s1 = 1988.0; n_ = 24;")
rem("import cotes_gpu as G\n", "import cotes_gpu as G\nimport famille as FA\n")
rem('"vert_fonce" if "vert_fonce" in FINIS else "gris_boitier"', '"FINI_R"')
open(f, "w", encoding="utf-8").write(t); print("ecrit", len(t))
