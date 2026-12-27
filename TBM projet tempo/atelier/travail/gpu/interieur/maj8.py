f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_interieur.py"
t = open(f, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:120]); t = t.replace(a, b)


# ---- caisson : plancher et cloison longitudinale reunis ; presse-etoupes avec leur cloison ; retours coupes sous les coins de levage et devant les fonds de joints de la caisse
rem('''    ajoute("INT_PLANCHER", exs([(LD - 4, ZP - 2), (LG, ZP - 2), (LG, ZP + 24), (LG - 2, ZP + 24), (LG - 2, ZP), (LD - 4, ZP)], S0, INC(ZP) + 4, TOLE), "Plancher du caisson électrique, tôle zinguée à bord relevé", (2, -4, 0), "[M] hauteur de la fiche (h 690) [E] forme", densite=.6)
    ajoute("INT_CLOISON_LONG", exl([(SA - .6, ZP - .8), (INC(ZP - .8) + .6, ZP - .8), (INC(ZT) + .6, ZT), (SA - .6, ZT)], LD - 2, LD, TOLE), "Cloison longitudinale : elle porte les équipements et sépare le côté droit, fermé", (-3, 0, 0), densite=.55)
''', '''    p = exs([(LD - 4, ZP - 2), (LG, ZP - 2), (LG, ZP + 24), (LG - 2, ZP + 24), (LG - 2, ZP), (LD - 4, ZP)], 76, INC(ZP) + 4, TOLE) + exl([(SA - .6, ZP - .8), (INC(ZP - .8) + .6, ZP - .8), (INC(ZT) + .6, ZT), (SA - .6, ZT)], LD - 2, LD, TOLE)
    ajoute("INT_CAISSON", p, "Plancher à bord relevé et cloison longitudinale : elle porte les équipements et sépare le côté droit, fermé", (-2, -4, 0), "[M] hauteur de la fiche (h 690) [E] forme", densite=.58)
''')
rem('''SA + 22, ZP - .8, ZH + 5, LG - 2, LG + .4, TOLE)
    ajoute("INT_CLOISON_AV", p, "Cloison avant, entre le compartiment du pupitre et la puissance ; les câbles la traversent par des presse-étoupes", (0, 0, 5), densite=.8)''',
    '''SA + 22, ZP - .8, ZH + 5, LG - 2, LG + .4, TOLE)
    pe = lambda r: rv([(0, 1.9 * r), (.85 * r, 1.9 * r), (.85 * r, 1.4 * r)], 6, "nickel", seuil=20) + rv([(.8 * r, 1.62 * r), (1.9 * r, 1.62 * r), (2.6 * r, 1.25 * r), (2.6 * r, .97 * r)], 9, "nickel")
    p = p + pe(8.6).T(ax(SA, Z_CAB, L_P + 96, ARRIERE, HAUT)) + pe(8.6).T(ax(SA, Z_CAB, L_N + 60, ARRIERE, HAUT)) + pe(9).T(ax(SA, 1318, -26, ARRIERE, HAUT))
    ajoute("INT_CLOISON_AV", p, "Cloison avant, entre le compartiment du pupitre et la puissance ; presse-étoupes des deux câbles 28 V et du faisceau", (0, 0, 5), densite=.8, ouvert=True)''')
rem('''_ex([(LG - 2, 26), (LG + .4, 26), (LG + .4, h(ZH) - 3), (LG - 2, h(ZH) - 3)], -.5, 22, TOLE, (), None).T(W)
    ajoute("INT_CLOISON_AR", p, "Cloison arrière inclinée, parallèle à la grande diagonale du flanc : elle ferme le compartiment des ventilateurs", (0, 3, -5), densite=.8)''',
    '''exl([tuple(a + INC_T * y + INC_N * x) for x, y in ((-.5, 26), (-.5, h(ZH - 1.5 + .5 * INC_N[1])), (22, h(ZH - 1.5 - 22 * INC_N[1])), (22, 26))], LG - 2, LG + .4, TOLE)
    p = p + pe(9).T(ax(*GLAND, (*INC_N, 0)))
    ajoute("INT_CLOISON_AR", p, "Cloison arrière inclinée, parallèle à la grande diagonale du flanc : elle ferme le compartiment des ventilateurs ; presse-étoupe de l'arrivée 400 V", (0, 3, -5), densite=.8, ouvert=True)''')
rem('''(S0, LG)], ZP + 1, ZC(S0) - 1, TOLE)''', '''(S0, LG)], 846, ZC(S0) - 1, TOLE)''')
# traverse et reglette
rem('''    p = exs([(302, ZH), (302, ZH - 2.5), (LG - 3, ZH - 2.5), (LG - 3, ZH)], SA - .5, INC(ZH) - 3, TOLE)
    ajoute("INT_TRAVERSE", p, "Plat haut qui relie les deux cloisons et porte la réglette", (3, 4, 0), densite=.7)
    z = ZH - 2; p = bo(380''', '''    p = exs([(302, ZH), (302, ZH - 2.5), (LG - 3, ZH - 2.5), (LG - 3, ZH)], SA - .5, INC(ZH) - 3, TOLE); z = ZH - 2; p = p + bo(380''')
rem('''"Réglette d'éclairage de l'intérieur, profilé d'aluminium", (5, 1, 0))''', '''"Réglette d'éclairage de l'intérieur, profilé d'aluminium, et le plat haut qui la porte d'une cloison à l'autre", (5, 1, 0), densite=.8)''')
# ---- transformateur et redresseur : boulons reunis, sorties avec les tresses, isolateurs avec le radiateur
rem('''    p = seme(vis(12, tige=6), [(SC + 75 * i, Z_YOKE - 42, e + 5.8) for i in (-2, -1, 0, 1, 2)]) + seme(vis(12, simple=True), [(SC + 150 * i, ZN + 42, e + 5.8) for i in (-1, 0, 1)])
    ajoute("INT_TRANSFO_BOULONS", p, "Tirants M12 du noyau", (18, 0, 0), ouvert=True, niv=1)
''', '''    BOULONS.append(seme(vis(12, tige=6), [(SC + 75 * i, Z_YOKE - 42, e + 5.8) for i in (-2, -1, 0, 1, 2)]) + seme(vis(12, simple=True), [(SC + 150 * i, ZN + 42, e + 5.8) for i in (-1, 0, 1)]))      # tirants M12 du noyau
''')
rem('''    ajoute("INT_TRANSFO_SORTIES", somme([bo(s - 14, s + 14, zf1 - 30, ZR + 58, l0 - 31, l0 - 26, CU) for s in SECOND]), "Six sorties de cuivre du secondaire basse tension", (10, 6, 0))
''', '')
rem('''    ajoute("INT_REDRESSEUR_RADIATEUR", p, "Radiateur d'aluminium à ailettes des six redresseurs, au potentiel du +28 V", (17, 9, 0), "[R] ITW 1400, V1 à V6 [E] dimensions", densite=1.1)
    p = Piece()
''', '')
rem('''    ajoute("INT_REDRESSEUR_ISOLATEURS", p, "Isolateurs hexagonaux et profilés qui portent le radiateur au-dessus du transformateur", (15, 5, 0), ouvert=True)
''', '''    ajoute("INT_REDRESSEUR_RADIATEUR", p, "Radiateur d'aluminium à ailettes des six redresseurs, au potentiel du +28 V, sur ses quatre isolateurs", (17, 9, 0), "[R] ITW 1400, V1 à V6 [E] dimensions", densite=1.1, ouvert=True)
''')
rem('''        p = p + bo(t - 9, t + 9, z - 14, z + 16, l - .2, l + 3.4, "cuivre")
    ajoute("INT_REDRESSEUR_TRESSES", p, "Tresses souples de cuivre étamé, du secondaire aux redresseurs", (14, 16, 0), densite=1.2, ouvert=True)''',
    '''        p = p + bo(t - 9, t + 9, z - 14, z + 16, l - .2, l + 3.4, "cuivre") + bo(t - 14, t + 14, Z_YOKE - 110, ZR + 58, l - 5, l, CU)
    ajoute("INT_REDRESSEUR_LIAISONS", p, "Six sorties de cuivre du secondaire et leurs tresses souples étamées vers les redresseurs", (11, 16, 0), densite=1.1, ouvert=True)''')
# ---- sortie 28 V
rem('''    ajoute("INT_SORTIE_SUPPORT", p, "Plaque isolante en stratifié et ses deux supports", (5, 3, 3), densite=.7)
''', '''    p = p + exs([(8, Z_TAB - 4), (166, Z_TAB - 4), (166, Z_TAB - 22), (169, Z_TAB - 22), (169, Z_TAB), (8, Z_TAB)], SA + 1, 545, TOLE) + bo(541, 545, ZP + .5, Z_TAB - 3, 124, 164, TOLE)
    ajoute("INT_SORTIE_SUPPORT", p, "Plaque isolante en stratifié sur ses deux supports, et tablette pliée des condensateurs", (5, 3, 3), densite=.75)
''')
rem('''    p = exs([(8, Z_TAB - 4), (166, Z_TAB - 4), (166, Z_TAB - 22), (169, Z_TAB - 22), (169, Z_TAB), (8, Z_TAB)], SA + 1, 545, TOLE) + bo(541, 545, ZP + .5, Z_TAB - 3, 124, 164, TOLE)
    ajoute("INT_CONDO_TABLETTE", p, "Tablette pliée des condensateurs", (10, 4, 4), densite=.8)
''', '')
rem('''bo(S_A - 14, S_A + 14, 1179, ZR, L_P - 19, L_P + 19, CU, .8)''', '''bo(S_A - 14, S_A + 14, 1179, ZR + 6, L_P - 19, L_P + 19, CU, .8)''')
rem('''[(494, ZR + 10, L_P, HAUT), (S_A, ZR + 4, L_P, HAUT), (S_B, ZR + 4, L_P, HAUT)''', '''[(494, ZR + 10, L_P, HAUT), (S_A, ZR + 10, L_P, HAUT), (S_B, ZR + 4, L_P, HAUT)''')
rem('''    p = p + seme(vis(8, ch=False), [(t, ZR + 34, LT - 82.8) for t in SECOND]); ajoute("INT_BOULONS_CUIVRE", p, "Boulons M10 et M8 des barres et des tresses", (14, 15, 4), ouvert=True, niv=1)
''', '''    p = p + seme(vis(8, ch=False), [(t, ZR + 34, LT - 82.8) for t in SECOND]) + seme(vis(6, simple=True), [(s, z, 57.8) for s in (326, 524) for z in (1040, 1238)] + [(439, 1113, 62.8)])      # M8 des tresses ; plaque isolante ; patte du contacteur
    ajoute("INT_BOULONS", somme(BOULONS + [p]), "Boulons : tirants M12 du transformateur, M10 des barres, M8 des tresses, M6 des supports", (18, 6, 2), ouvert=True, niv=1)
''')
rem('''    p = bo(S_A - 14, 508, ZR + .2, ZR + 4.2, L_P - 15, L_P + 15, "cuivre") + bo(426, 474, ZR - 14, ZR + 21, L_P - 21, L_P + 21, "plastique_blanc", 3) + bo(422, 428, ZR - 12, ZR + 19, L_P - 19, L_P + 19, "alu_brut", 1) + bo(472, 478, ZR - 12, ZR + 19, L_P - 19, L_P + 19, "alu_brut", 1)''',
    '''    z = ZR + 8; p = bo(S_A - 14, 508, z - 1.8, z + 2.2, L_P - 15, L_P + 15, "cuivre") + bo(426, 474, z - 17, z + 18, L_P - 21, L_P + 21, "plastique_blanc", 3) + bo(422, 428, z - 15, z + 16, L_P - 19, L_P + 19, "alu_brut", 1) + bo(472, 478, z - 15, z + 16, L_P - 19, L_P + 19, "alu_brut", 1)''')
rem('''bo(S_B - 34, S_A + 34, 1100, 1108, 57.5, 63, TOLE, 1)''', '''bo(S_B - 30, S_A + 46, 1102, 1124, 57.6, 63, TOLE, 1)''')
rem('''    ajoute("INT_CONDENSATEURS", p, "Batterie de six condensateurs de filtrage 28 V", (14, 6, 4), "[E]", ouvert=True, densite=1.1)
    z = Z_TAB + 114; p = somme(''', '''    z = Z_TAB + 114; p = p + somme(''')
rem('''    ajoute("INT_CONDO_BARRES", p, "Barrettes de cuivre des condensateurs et leurs vis", (14, 10, 4), ouvert=True)
''', '''    ajoute("INT_CONDENSATEURS", p, "Batterie de six condensateurs de filtrage 28 V, barrettes de cuivre et vis", (14, 6, 4), "[E]", ouvert=True, densite=1.1)
''')
# ---- cables
rem('''zg = 796.0; PLUS''', '''zg = Z_CAB; PLUS''')
rem('''(62, 780, s), (13, 729, s)])''', '''(62, 780, s), (20, 736, s)])''')
rem('''    ajoute("INT_CABLES_PUISSANCE", p, "Deux câbles de sortie 50 mm², des bornes 28 V à la bouche avant", (13, 2, 9), "[E] section de la fiche", ouvert=True)
    b, _ = B.au_long(souple(np.array(PLUS) * m, .8), 2.6), None; t = B.au_long(souple(np.array(PLUS) * m, .8), 2.6)[1]; p = rv(''', '''    b, t = B.au_long(souple(np.array(PLUS) * m, .8), 2.6); p = p + rv(''')
rem('''repere(b[0], t))''', '''repere(b, t))      # manchons de repérage : rouge pour le plus, bleu pour le moins''')
rem('''    ajoute("INT_CABLES_REPERES", p, "Manchons de repérage : rouge pour le plus, bleu pour le moins", (13, 3, 9), ouvert=True)
''', '''    ajoute("INT_CABLES_PUISSANCE", p, "Deux câbles de sortie 50 mm², des bornes 28 V à la bouche avant, manchons rouge et bleu", (13, 2, 9), "[E] section de la fiche", ouvert=True)
''')
i = t.index("    pe = lambda r: rv([(0, 1.9 * r)", t.index("def cables():")); j = t.index("\n", t.index('ajoute("INT_PRESSE_ETOUPES"', i)) + 1; t = t[:i] + t[j:]
# ---- commande : goulotte avec l'appareillage, resistance avec le filtre
rem('''    p = p + bo(s, s + 8, ZD - 22, ZD + 22, r + 2, r + 40, N, 1); ajoute("INT_APPAREILLAGE", p, "Rail : disjoncteur général Q1, circuits auxiliaires, relais et borniers", (18, 3, -3), "[R] ITW 1400, Q1 [E] dessin", densite=1.2)
''', '''    p = p + bo(s, s + 8, ZD - 22, ZD + 22, r + 2, r + 40, N, 1)
''')
rem('''s1 = S_GOUL[1]; p = exs(''', '''s1 = S_GOUL[1]; p = p + exs(''')
rem('''    ajoute("INT_GOULOTTE", p, "Goulotte fendue où courent les fils de commande", (16, 5, -3))
''', '''    ajoute("INT_APPAREILLAGE", p, "Rail : disjoncteur général Q1, circuits auxiliaires, relais et borniers ; au-dessus, la goulotte fendue des fils", (18, 3, -3), "[R] ITW 1400, Q1 [E] dessin", densite=1.1)
''')
rem('''for z_, d in ((883.8, HAUT),)]); ajoute("INT_FILTRE_SECTEUR", p, "Filtre antiparasite de l'arrivée 400 V, boîtier d'aluminium", (8, -2, -3), "[E] organe ajouté", ouvert=True)
    z_, l_ = 936.0, l + 34; p = rv(''', '''for z_, d in ((883.8, HAUT),)])
    z_, l_ = 936.0, l + 34; p = p + rv(''')
rem('''    ajoute("INT_RESISTANCE", p, "Résistance de décharge des condensateurs, tube émaillé sur deux pattes", (8, 1, -3), "[R] ITW 1400, R1 [E] dessin", ouvert=True)
''', '''    ajoute("INT_FILTRE_RESISTANCE", p, "Filtre antiparasite de l'arrivée 400 V, et résistance de décharge des condensateurs sur ses deux pattes", (8, -1, -3), "[R] ITW 1400, R1 [E] dessin ; filtre ajouté", ouvert=True)
''')
# ---- fils de la bobine du contacteur : sous le contacteur, devant la plaque, puis le long de la cloison avant jusqu'au presse-etoupe
i = t.index("    p = p + somme([fil([(s, 1111, 138)"); j = t.index("\n", i) + 1
t = t[:i] + '''    for i, s in enumerate((350, 396)):                                            # bobine du contacteur : sous lui, devant la plaque isolante, puis le long de la cloison avant jusqu'au presse-étoupe
        p = p + fil([(s, 1111, 138), (s - 2, 1106, 148), (s - 6, 1094, 147), (s - 10, 1088 - 3 * i, 130), (s - 13, 1087 - 3 * i, 82), (s - 26, 1087 - 3 * i, 67)] + ([(326, 1084, 66)] if i else []) + [(303 + 4 * i, 1102, 62), (300 + 5 * i, 1180, 42), (299 + 5 * i, 1290, 0), (299 + 5 * i, zc - 6, -20)], 1.6, 4, C[i], 30, False)
''' + t[j:]
# ---- ventilation : virole avec sa platine
rem('''        ajoute("INT_VENTIL_PLATINE_" + cote, q.T(M), "Platine noire du ventilateur %s, à bords pliés : elle ferme toute la vue derrière la grille en L" % mot, e(5, 0, -4), "[M] tracé de la grille [E] forme", densite=.7)
        q = rv(''', '''        q = q + rv(''')
rem('''        ajoute("INT_VENTIL_VIROLE_" + cote, q.T(M), "Virole du ventilateur %s, entrée arrondie" % mot, e(7, 0, -4), densite=.7, ouvert=True)
''', '''        ajoute("INT_VENTIL_PLATINE_" + cote, q.T(M), "Platine noire et virole du ventilateur %s : elle ferme toute la vue derrière la grille en L" % mot, e(5, 0, -4), "[M] tracé de la grille [E] forme", densite=.7, ouvert=True)
''')
rem('''PIECES = []
''', '''PIECES, BOULONS = [], []
''')
rem('''    for L in (PIECES, LIGNES, FEUX): L.clear()''', '''    for L in (PIECES, BOULONS, LIGNES, FEUX): L.clear()''')
rem('''CAP_L = 292.0  ''', '''Z_CAB = 796.0                                                                     # passage des deux câbles 28 V dans la cloison avant
CAP_L = 292.0  ''')
open(f, "w", encoding="utf-8").write(t); print("ecrit", len(t), t.count("    ajoute("))
