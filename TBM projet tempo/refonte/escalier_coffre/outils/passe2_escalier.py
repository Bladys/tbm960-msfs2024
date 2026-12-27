# -*- coding: utf-8 -*-
"""deuxieme passe : cotes arrondies, conges des poches, decalcomanies, grain, bandes antiderapantes."""
import sys
F = sys.argv[1]; t = open(F, encoding="utf-8").read()


def rem(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:120]); t = t.replace(a, b)


# ------------------------------------------------ limon avant : vraies poches a conge ; huit fixations en decalcomanie
rem("""    vis8 = [(rond(u, v, .125, 10, .05 + .11 * i), FOND - .07, .015, "fond_vis") for i, (u, v) in enumerate(((11.46, -11.64), (10.89, -12.29), (11.59, -12.31), (11.11, -12.93), (12.36, -12.84), (11.89, -13.50), (12.58, -13.52), (12.09, -14.12)))]
    p = p + couche(dalle(ame, ZA, FOND, .015, .02, vis8), 52)""", """    p = p + couche(dalle(ame, ZA, FOND, .015, .02), 52)""")
rem("""    p = p + couche(dalle(cadre, FOND - .02, CADRE, .035, 0, [(nervures(q, r), None, .015, None) for q, r in P]), 52)""", """    p = p + couche(dalle(cadre, FOND - .02, CADRE, .035, 0, [(nervures(q, r + .05), FOND + .004, .018, "alu_brosse", .72 * (r + .05)) for q, r in P]), 52)      # fraisage : coins ronds, conge au pied des parois, fond satine""")
rem("""def limon_avant():""", """VIS8 = ((11.46, -11.64), (10.89, -12.29), (11.59, -12.31), (11.11, -12.93), (12.36, -12.84), (11.89, -13.50), (12.58, -13.52), (12.09, -14.12))      # huit fixations au fond de la grande poche du limon avant [M]


def limon_avant():""")
rem("""    f = 7.55; poches = [(nervures([(8.92, -8.80), (10.38, -10.15), (10.50, -10.92), (10.25, -11.18), (8.16, -9.60)], .13), f, .02, None),
              (nervures([(10.86, -10.86), (13.95, -13.96), (12.84, -14.46), (10.55, -11.78)], .12), f, .02, None),
              (nervures([(14.18, -14.32), (14.72, -14.90), (14.58, -15.06), (13.30, -14.74)], .06), f, .02, None),
              (nervures([(13.26, -15.04), (14.20, -15.24), (14.66, -15.46), (14.52, -15.86), (14.56, -16.10), (14.36, -16.28), (14.12, -16.24), (13.30, -15.46)], .07), f, .02, None),""", """    f = 7.55; poches = [(nervures([(8.92, -8.80), (10.38, -10.15), (10.50, -10.92), (10.25, -11.18), (8.16, -9.60)], .15), f, .02, "alu_brosse", .11),
              (nervures([(10.86, -10.86), (13.95, -13.96), (12.84, -14.46), (10.55, -11.78)], .14), f, .02, "alu_brosse", .11),
              (nervures([(14.18, -14.32), (14.72, -14.90), (14.58, -15.06), (13.30, -14.74)], .06), f, .02, "alu_brosse"),
              (nervures([(13.26, -15.04), (14.20, -15.24), (14.66, -15.46), (14.52, -15.86), (14.56, -16.10), (14.36, -16.28), (14.12, -16.24), (13.30, -15.46)], .07), f, .02, "alu_brosse"),""")
rem("""def vis_limons():
    \"\"\"petites vis de la plaque arriere, gros boulons des bras, boulon noir de l'axe avant.\"\"\"
    v = tete(.24, .05, "croix"); q = Piece()
    for u, w in ((3.58, -.08), (6.78, -5.45), (8.72, -8.52), (7.72, -9.36)): q = q + v.T(tra(u, w, CADRE - .025))
""", """def petites_vis():
    \"\"\"vis fraisees des limons, affleurantes, et fixations au fond de la grande poche avant : decalcomanies.\"\"\"
    ar = tetes([((u, w, -CADRE), (0, 0, -1)) for u, w in ((3.58, -.08), (6.78, -5.45), (8.72, -8.52), (7.72, -9.36))], .25); av = tetes([((u, w, CADRE), (0, 0, 1)) for u, w in ((6.55, -5.35), (4.05, -1.35))], .25)
    p = ar + av + tetes([((u, w, FOND + .004), (0, 0, 1)) for u, w in VIS8], .24); p.sens = True; return p


def vis_limons():
    \"\"\"gros boulons des bras, boulon noir de l'axe avant.\"\"\"
    q = Piece()
""")
rem("""    p = p + v.T(tra(6.55, -5.35, CADRE - .025)) + v.T(tra(4.05, -1.35, CADRE - .025)) + dalle(rond(*P1, .37, 6, .2)""", """    p = p + dalle(rond(*P1, .37, 6, .2)""")
rem("""    met(vis_limons(), "ESC_LIMONS_VIS", E_, "Vis et boulons des limons", "[M] [P]", (0, 0, 0), niv=1, densite=1.2)""", """    met(vis_limons(), "ESC_LIMONS_VIS", E_, "Boulons des limons", "[M] [P]", (0, 0, 0), niv=1, densite=1.2); met(petites_vis(), "ESC_LIMONS_VIS_FRAISEES", E_, "Vis fraisées des limons, affleurantes", "[M] [P]", (0, 0, 0), atlas="U")""")
# ------------------------------------------------ cotes du tapis
rem("""def cotes_tapis(u0, n, w0, w1, v0, h=.095, larg=.375, saute=None):
    \"\"\"cotes arrondies du tapis de caoutchouc, le long de w ; saute(i) rend la liste des troncons (w0, w1) de la cote i.\"\"\"
    l = larg / 2; prof = [(-l, -.012), (l, -.012), (l, .55 * h), (.72 * l, .88 * h), (.30 * l, h), (-.30 * l, h), (-.72 * l, .88 * h), (-l, .55 * h)]; R = Piece()
    for i in range(n):
        u = u0 + i * PAS
        for a, b in (saute(i) if saute else [(w0, w1)]):
            R = R + loft([[(u + x * k, v0 + y * k2, -w) for x, y in prof] for w, k, k2 in ((a, .80, .72), (a + .06, 1, 1), (b - .06, 1, 1), (b, .80, .72))], "antiderapant")
    return R""", """def cotes_tapis(u0, n, w0, w1, v0, h=.105, larg=.40, saute=None):
    \"\"\"cotes arrondies du tapis de caoutchouc, le long de w, separees par un sillon etroit [M] N2PD ; saute(i) rend la liste des troncons (w0, w1) de la cote i. Ouvertes dessous et couchees au bout jusqu'a la tole : le dessous n'est jamais vu.\"\"\"
    l = larg / 2; prof = np.array([(-l, -.012), (-l, .52 * h), (-.68 * l, .90 * h), (0, h), (.68 * l, .90 * h), (l, .52 * h), (l, -.012)]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]; d -= d[-1] / 2; m = len(prof); R = Piece()
    for i in range(n):
        u = u0 + i * PAS
        for a, b in (saute(i) if saute else [(w0, w1)]):
            S = ((a, .72, .10), (a + .075, 1, 1), (b - .075, 1, 1), (b, .72, .10)); V = [(u + x * k, v0 - .012 + (y + .012) * k2, -w) for w, k, k2 in S for x, y in prof]
            R = R + Piece().ajoute(V, [(j * m + t, (j + 1) * m + t, (j + 1) * m + t + 1, j * m + t + 1) for j in range(3) for t in range(m - 1)], [[(S[j + e][0], d[t + f]) for e, f in ((0, 0), (1, 0), (1, 1), (0, 1))] for j in range(3) for t in range(m - 1)], "antiderapant")
    R.sens = True; R.angle = 70.0; return R""")
rem("""_tri([N[3][1]], .285, True, NOIR, 0)
    for i in range(3): R = R + _mur(N[i][1], N[i + 1][1], N[i][0], N[i + 1][0], NOIR, 2000 + 60 * i)
    return propre(R).T(PL)""", """_tri([N[3][1]], .285, True, CAOUT, 0)      # le fond des sillons est du caoutchouc
    return propre(R + manteau([(C_, z) for z, C_ in N], NOIR, 2000)).T(PL)""")
# ------------------------------------------------ couture du tablier
rem("""def couture():
    \"\"\"couture sellier : une ligne de points de part et d'autre du pli de la garniture.\"\"\"
    return loft([[(4.215 + x, -.74 + y, f) for x, y in ((-.03, -.035), (.022, -.018), (.032, 0), (.022, .018), (-.03, .035))] for f in (-6.86, 6.86)], "cuir_noir") + loft([[(4.355 + x, -1.00 + y, f) for x, y in ((-.03, -.03), (.012, -.012), (.018, 0), (.012, .012), (-.03, .03))] for f in (-6.86, 6.86)], "cuir_noir")""", """def couture():
    \"\"\"couture sellier : un rang de points sombres de part et d'autre du pli de la garniture [M] N2PD.\"\"\"
    R = Piece()
    for a, b, t in (((4.10, -.12), (4.20, -.62), .86), ((4.33, -.92), (4.60, -2.55), .075)):
        a, b = np.array(a), np.array(b); q = a + t * (b - a); n = np.array([a[1] - b[1], b[0] - a[0]]); n /= np.linalg.norm(n); R = R + RB.ruban([(*q, f) for f in (-6.84, 6.84)], (*n, 0), "couture_sombre", largeur=.17, leve=.004)
    R.sens = True; return R""")
rem("""met(tablier(), "ESC_TABLIER", E_, "Face avant garnie du palier", "[M] [P]", (3, 3, 0)); met(couture(), "ESC_TABLIER_COUTURE", E_, "Couture de la garniture du palier", "[P]", (3.4, 3, 0), niv=1);""", """met(tablier(), "ESC_TABLIER", E_, "Face avant garnie du palier", "[M] [P]", (3, 3, 0), detail="GARNITURE", densite=D_GRAIN); met(couture(), "ESC_TABLIER_COUTURE", E_, "Deux rangs de couture de la garniture du palier", "[M]", (3.4, 3, 0), atlas="U");""")
rem("""TAB = [(3.36, .270),""", """D_GRAIN = 1.0                                                    # toutes les garnitures grenees de la planche T ont la meme finesse
TAB = [(3.36, .270),""")
# ------------------------------------------------ contremarche : bord tombe sans dos cache
rem("""    bord = revolution([(-.055, 1.41), (-.012, 1.47), (.012, 1.46), (.014, 1.40), (-.03, 1.335), (-.20, 1.325), (-.20, 1.36), (-.06, 1.375)], 40, NOIR, ferme=True, seuil=40)""", """    bord = revolution([(-.066, 1.375), (-.20, 1.36), (-.20, 1.325), (-.045, 1.332), (.004, 1.365), (.016, 1.41), (.006, 1.462), (-.008, 1.475)][::-1], 40, NOIR, ferme=False, seuil=75)""")
# ------------------------------------------------ marches
rem("""    met(loft([[(p, q, f) for p, q in corps] for f in (-g, g)], NOIR) + gauche_droite(""", """    tole_ = loft([[(p, q, f) for p, q in corps] for f in (-g, g)], NOIR); tole_.m = [CAOUT if len(f) == 4 and all(abs(tole_.v[i][1] - v + .125) < 1e-6 for i in f) else m_ for f, m_ in zip(tole_.f, tole_.m)]      # dessus : le fond des sillons du tapis
    met(tole_ + gauche_droite(""")
rem("""for f in (-g + .03, g - .03)])
    met(lisse(z, 40),""", """for f in (-g + .03, g - .03)])
    for s in (1, -1): z = z + loft([[(p, v + q, s * f) for q, f in ((-.13, 6.115), (-.075, 6.12), (-.066, 6.135), (-.066, 6.190), (-.075, 6.205), (-.13, 6.21))[::s]] for p in (u0 + .11, u1 - .27)])      # filet clair au bout des cotes, contre les joues [M] N2PD
    met(lisse(z, 50),""")
rem("""    m = (np.array([u1, v]) + b) / 2 + e * k + .02 * t; q = Piece(); vs = tete(.36, .05, "croix", VIS, 12)
    for f in (-5.80, -1.93, 1.93, 5.80): q = q + vs.T(repere((*(m - .022 * k), f), (*k, 0), (0, 0, 1)) @ rot("Z", 20 * f))
    met(q, "ESC_%s_VIS" % nom, "ESC_" + nom, LIB[nom][3], "[M] [P]", tuple(np.array(ECL[nom]) + (8, 0, 0)), niv=1, densite=1.4)""", """    m = (np.array([u1, v]) + b) / 2 + e * k + .02 * t
    met(tetes([((*m, f), (*k, 0), 20 * f) for f in (-5.80, -1.93, 1.93, 5.80)], .37), "ESC_%s_VIS" % nom, "ESC_" + nom, LIB[nom][3], "[M] [P]", tuple(np.array(ECL[nom]) + (8, 0, 0)), atlas="U")""")
rem("""LIB[nom][4], "[M] [P]", tuple(np.array(ECL[nom]) + (0, -5, 0)))""", """LIB[nom][4], "[M] [P]", tuple(np.array(ECL[nom]) + (0, -5, 0)), detail="GARNITURE", densite=D_GRAIN)""")
rem("""    jm = [(13.18, -9.66), (13.24, -8.62), (13.08, -8.46), (11.76, -8.43), (9.83, -8.28), (8.10, -8.12)] + arc(P1, .56, 52, 205) + [(6.42, -9.20), (6.75, -9.50), (12.95, -9.72)]""", """    coin_ = lambda C, R: adouci(C, R, 18)[1:-1]      # coins ronds : le premier et le dernier point ne servent qu'a la direction
    jm = coin_([(12.0, -9.70), (13.20, -9.73), (13.25, -8.46), (11.76, -8.43), (9.83, -8.28), (8.10, -8.12)], [0, .16, .24, 2.5, 2.5, 0]) + [(8.10, -8.12)] + arc(P1, .56, 52, 205) + coin_([(6.36, -9.0), (6.42, -9.50), (12.0, -9.70)], [0, .26, 0])""")
rem("""    jb = [(22.66, -19.40), (22.60, -18.58), (22.42, -18.43), (18.5, -18.33), (16.2, -18.17), (15.46, -17.85), (14.86, -17.35), (14.38, -16.98)] + arc(P2, .50, 50, 188) + [(13.12, -17.75), (13.22, -18.60), (13.36, -19.72), (13.52, -19.86), (16.9, -19.72), (22.40, -19.50)]
    ja = jb[1:-4] + [(13.32, -19.60), (13.34, -20.44), (13.50, -20.62), (22.46, -20.81), (22.62, -20.66)]""", """    dessus = coin_([(22.66, -19.0), (22.60, -18.43), (18.5, -18.33), (16.2, -18.17), (15.46, -17.85), (14.86, -17.35), (14.38, -16.98)], [0, .24, 3.0, 2.2, 1.6, 1.6, 0]) + [(14.38, -16.98)] + arc(P2, .50, 50, 188) + [(13.12, -17.75), (13.22, -18.60)]
    jb = dessus + coin_([(13.22, -18.60), (13.37, -19.87), (16.9, -19.72), (22.68, -19.49), (22.66, -19.0)], [0, .22, 4.0, .16, 0])
    ja = dessus + coin_([(13.22, -18.60), (13.34, -20.62), (22.64, -20.82), (22.60, -18.43)], [0, .22, .18, 0])""")
# ------------------------------------------------ charnieres : vis de laiton en decalcomanie
rem("""    noir, poli = Piece(), Piece()
    for s in (1, -1):""", """    noir, poli = Piece(), Piece(); vis = []
    for s in (1, -1):""")
rem("""        v = tete(.27, .06, "croix", LAITON, 14)
        for x_, z_ in ((-1.24, -.42), (-1.24, .66), (.18, .74)): poli = poli + v.T(M @ Z @ tra(x_, -h + .11, z_) @ rot("X", -90))
    return noir, poli""", """        for x_, z_ in ((-1.24, -.42), (-1.24, .66), (.18, .74)): vis.append((F.applique(M @ Z, (x_, -h + .125, z_)), tuple(n_), 40 * x_ + 70 * z_))
    return noir, poli, tetes(vis, .30, "vis_doree")""")
rem("""    n, p = charnieres(); met(n,""", """    n, p, v = charnieres(); met(v, "ESC_PALIERS_VIS", "FUSELAGE", "Vis de laiton des paliers de la charnière", "[P]", (0, -7, 0), atlas="U"); met(n,""")
# ------------------------------------------------ marchepied
rem("""    p = dalle(C, z0, z1, .04, .04, [(q, f, .015, None, .10) for q in (p1, p2, rect(.735, 2.27, .24, .0725, -6.79, 30), rect(.735, -bas - 8.22, .24, .0725, (bas - 8.22) / 2, 30))], POLI)""", """    p = dalle(C, z0, z1, .05, .05, [(q, f, .022, None, .20) for q in (p1, p2, rect(.735, 2.27, .30, .0725, -6.79, 22.5), rect(.735, -bas - 8.22, .30, .0725, (bas - 8.22) / 2, 22.5))], POLI)""")
rem("""        z = ZM[0]; t = revolution([(z + .03, 0), (z + .03, .276), (z - .07, .276), (z - .108, .238), (z - .108, 0)], 24, LAITON, ferme=False, seuil=30); g = ZM[1] - .02""", """        z = ZM[0]; t = revolution([(z + .03, .276), (z - .066, .276), (z - .080, .270), (z - .108, .236), (z - .112, .228), (z - .112, 0)], 28, OR_, ferme=False, seuil=75); g = ZM[1] - .02      # large chanfrein poli, face satinee [M] F-HAHF de tout pres""")
rem("""a.m = [LAITON if np.mean([a.v[i][2] for i in q]) > 2.9 else m for q, m in zip(a.f, a.m)]""", """a.m = [OR_ if np.mean([a.v[i][2] for i in q]) > 2.9 else m for q, m in zip(a.f, a.m)]""")
rem("""AX, AY = K.MP_A                                                  # axe""", """OR_ = "boitier_beige"                                            # or pale des goupilles, ton champagne [M] F-HAHF
AX, AY = K.MP_A                                                  # axe""")
rem("""    return antiderapee(dalle(rect(.98, .74, .07, .03, -2.10), -1.7625, 1.7625, .03, .03, [], NOIR), rect(.72, .02, .0, .03, -2.10))


def antiderapee(p, _=None):
    \"\"\"dessus de la marche : trois bandes rugueuses en leger relief, sur la face tournee vers le haut une fois sortie.\"\"\"
    R = p; v = np.asarray(p.v); y0 = v[:, 1].min(); x0, x1 = v[:, 0].min(), v[:, 0].max(); z1 = v[:, 2].max() - .16; l = (x1 - x0 - .20) / 3
    for i in range(3): R = R + dalle([(-z1, 0), (z1, 0), (z1, 1), (-z1, 1)], -.02, .022, .018, 0, [], "antiderapant").T(np.array([[0, l - .06, 0, x0 + .13 + i * l], [0, 0, -1, y0], [1, 0, 0, 0], [0, 0, 0, 1.0]]))
    return R""", """    return dalle(rect(.98, .74, .09, .03, -2.10), -1.7625, 1.7625, .03, .03, [], NOIR)


def bande_marche(p):
    \"\"\"bande de caoutchouc rainuree collee sur le dessus d'une marche (face y mini, tournee vers le haut une fois sortie) [M] F-HAHF de tout pres.\"\"\"
    v = np.asarray(p.v); y0 = v[:, 1].min(); x0, x1 = v[:, 0].min(), v[:, 0].max(); z1 = v[:, 2].max() - .10; l = (x1 - x0) / 2 - .09; return RB.ruban([((x0 + x1) / 2, y0, z) for z in (-z1, z1)], (0, -1, 0), "antiderapant", section=[(-l, -.004), (-l + .03, .026), (l - .03, .026), (l, -.004)])""")
rem("""    p = antiderapee(dalle(rect(.96, .54, .07), -2.30, 2.30, .03, .03, [], NOIR)); e = dalle""", """    p = dalle(rect(.96, .54, .09), -2.30, 2.30, .03, .03, [], NOIR); e = dalle""")
rem("""    v = tete(.32, .05, "croix", VIS, 12); w = tete(.27, .045, "six", "acier_usine", 14); R = Piece()
    for x, z in ((AX - .84, 1.30), (AX - .84, 0), (AX - .84, -1.30), (AX + .50, 1.36), (AX + .50, -1.36)): R = R + v.T(tra(x, -11.30, K.A_M + z) @ rot("X", -90) @ rot("Z", 31 * z + 20 * x))
    for z in (.80, -.40): R = R + w.T(K.MP_T @ tra(AX, AY + R_NOY - .012, z) @ rot("X", -90))
    return R""", """    return tetes([((x, -11.29, K.A_M + z), (0, 1, 0), 31 * z + 20 * x) for x, z in ((AX - .84, 1.30), (AX - .84, 0), (AX - .84, -1.30), (AX + .50, 1.36), (AX + .50, -1.36))], .33) + tetes([(F.applique(K.MP_T, (AX, AY + R_NOY + .003, z)), K.MP_T[:3, 1]) for z in (.80, -.40)], .26)""")
rem("""    v = tete(.25, .05, "croix", VIS, 12); R = Piece(); d = np.array([-math.sin(K.MP_LD""", """    R = []; d = np.array([-math.sin(K.MP_LD""")
rem("""    for z in (1.45, -1.47, -2.06): R = R + v.T(repere((*q, z), (*n, 0), (0, 0, 1)) @ rot("Z", 25 + 40 * z))
    R = R + v.T(repere((*(q - n * .095), 2.055), (*n, 0), (0, 0, 1)) @ rot("Z", 10))
    for z in (1.42, -1.42): R = R + v.T(tra(NZ[0] - .42, NZ[1] + RN - .012, z) @ rot("X", -90) @ rot("Z", 50 * z))
    return R""", """    for z in (1.45, -1.47, -2.06): R.append(((*(q + n * .012), z), (*n, 0), 25 + 40 * z))
    R.append(((*(q - n * .083), 2.055), (*n, 0), 10))
    for z in (1.42, -1.42): R.append(((NZ[0] - .42, NZ[1] + RN, z), (0, 1, 0), 50 * z))
    return tetes(R, .26)""")
rem("""    v = tete(.26, .03, "croix", VIS, 12, bombe=.5); return gauche_droite(lambda s: somme([v.T(tra(x, -2.10, ZM[1] - .012) @ rot("Z", 60 * x)) for x in (-.18, .24)]))""", """    return tetes([((x, -2.10, s * ZM[1]), (0, 0, s), 60 * x) for x in (-.18, .24) for s in (1, -1)], .27)""")
rem("""    v = tete(.27, .05, "croix", VIS, 14); q = J2 + _nj(B3J) * (HJ - .012) - .29 * _dj(B3J)
    return gauche_droite(lambda s: v.T(repere((*q, 2.645), (*_nj(B3J), 0), (0, 0, 1)) @ rot("Z", 33))) + tete(.30, .05, "six", "alu_brut", 16).T(M_BARR @ tra(.468, .02, 2.0) @ rot("Y", 90))""", """    q = J2 + _nj(B3J) * HJ - .29 * _dj(B3J); return tetes([((*q, s * 2.645), (*_nj(B3J), 0), 33 * s) for s in (1, -1)] + [(F.applique(M_BARR, (.48, .02, 2.0)), M_BARR[:3, 0], 0)], .28)""")
rem(""""Vis de la platine et du noyau de la charnière", "[P] [E]", (0, -2, 0), niv=1, densite=1.2)""", """"Vis de la platine et du noyau de la charnière", "[P] [E]", (0, -2, 0), atlas="U")""")
rem(""""Vis du nez poli et de la marche haute", "[P]", (-5, 7, 0), MH, niv=1, densite=1.4)""", """"Vis du nez poli et de la marche haute", "[P]", (-5, 7, 0), MH, atlas="U")""")
rem(""""Vis de la marche basse", "[P]", (-8, 2, 0), MB, niv=1, densite=1.4)""", """"Vis de la marche basse", "[P]", (-8, 2, 0), MB, atlas="U")
    met(bande_marche(marche_haute()), "MP_MARCHE_HAUTE_BANDE", H_, "Bande antidérapante de la marche haute", "[M] [P]", (8, 1, 0), MH, atlas="R"); met(bande_marche(dalle(rect(.96, .54, .09), -2.30, 2.30, .03, .03)).T(M_BARR), "MP_MARCHE_BASSE_BANDE", B_, "Bande antidérapante de la marche basse", "[M] [P]", (-8, 1, 0), MB, atlas="R")
    met(bande_palette(), "MP_PALETTE_BANDE", H_, "Bande antidérapante de la palette", "[M] [P]", (-3, 4, 0), K.MP_T, atlas="R")""")
rem("""def platine():
    \"\"\"Platine noire""", """def bande_palette():
    \"\"\"caoutchouc rainure sur la palette, entre le nez poli et la charniere [P] F-HAHF.\"\"\"
    x0, x1 = AX + .95, NZ[0] - .66; m, l = (x0 + x1) / 2, (x1 - x0) / 2; w = ZM[0] - .10; return RB.ruban([(m, Y_PAL, z) for z in (-w, w)], (0, 1, 0), "antiderapant", section=[(-l, -.004), (-l + .03, .026), (l - .03, .026), (l, -.004)][::1])


def platine():
    \"\"\"Platine noire""")
# ------------------------------------------------ rampe : petites vis affleurantes
rem("""    v = tete(.20, .035, "six", VIS, 12)
    for a in (0, 90, 180, 270): p = p + v.T(tra(.53, 0, 0) @ rot("X", -a) @ tra(0, 0, RT - .020))
    return p + tete(.13, .02, "six", VIS, 10).T(tra(LT - .34, 0, 0) @ rot("X", 25) @ tra(0, 0, RT - .010))""", """    return p


def vis_tube_affleurantes():
    r = [(tra(.53, 0, 0) @ rot("X", -a), .19) for a in (0, 90, 180, 270)] + [(tra(LT - .34, 0, 0) @ rot("X", 25), .13)]; p = somme([tetes([(F.applique(M, (0, 0, RT + .002)), M[:3, 2])], d) for M, d in r]); p.sens = True; return p""")
rem(""""Vis du tube : articulation de la biellette, racine et embout", "[P]", (6, 5, -2), MT, niv=1, densite=1.2)""", """"Vis du tube : articulation de la biellette", "[P]", (6, 5, -2), MT, niv=1, densite=1.2); met(vis_tube_affleurantes(), "RAMPE_VIS_FRAISEES", R_, "Petites vis de la racine du tube et de l'embout", "[P]", (6, 5, -2), MT, atlas="U")""")
open(F, "w", encoding="utf-8", newline="\n").write(t); print("ok", len(t))
