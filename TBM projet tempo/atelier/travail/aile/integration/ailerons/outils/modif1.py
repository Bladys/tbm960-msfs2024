import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons/outils"]
from remplace import applique
FD = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile/"
applique(FD + "pieces_aile_gauchissement.py", [
# biellettes du compensateur : contre-ecrou et ridoir avances
("""tige(.62, 1.95, .078, 10, "acier_usine", ch=.01) + six_pans(.29, .09, fin="cadmium_jaune", z0=.80, deux_faces=True) + six_pans(.33, .62, fin="acier_usine", z0=.93, deux_faces=True) + six_pans(.29, .09, fin="cadmium_jaune", z0=1.59, deux_faces=True)""",
 """tige(.62, 1.95, .078, 10, "acier_usine", ch=.01) + six_pans(.29, .09, fin="cadmium_jaune", z0=.92, deux_faces=True) + six_pans(.33, .56, fin="acier_usine", z0=1.03, deux_faces=True) + six_pans(.29, .09, fin="cadmium_jaune", z0=1.61, deux_faces=True)"""),
("""Chape a deux oreilles, bout filete, contre-ecrou, ridoir six pans, contre-ecrou, tube\"\"\"""",
 """Chape a deux oreilles, bout filete (nu sous le bord avant du compensateur, qui descend jusque-la a +14 deg), contre-ecrou, ridoir six pans, contre-ecrou, tube\"\"\""""),
# profils des ferrures du spoiler : posees sous la plaque (dessous a 16,3 mm au-dessus de l'axe dans leur repere), cols releves
("""# profils des bras (mm, repere de la ferrure) : le col passe sous la levre de la peau, sinon il la heurterait a 58 deg
JOUE = [(-7.2, 1.5), (-6.4, -4.5), (-2.0, -9.5), (6.0, -14.2), (18, -17.5), (30, -20.6), (Q_F[0] - 3, Q_F[1] - 8.6), (Q_F[0] + 5.5, Q_F[1] - 6.8), (62, -8.0), (103, 4.5), (104, 9.3), (19.2, 9.3), (18.4, 3.0), (17.6, -4.2), (13.5, -6.6), (8.8, -3.0), (7.4, 1.8), (3.6, 6.6), (-2.6, 7.0)]
GRIFFE = [(-7.2, 1.2), (-6.8, -3.4), (-2.0, -12.5), (5.0, -21.5), (13, -28.0), (23, -30.2), (32, -27.0), (37.5, -18.0), (42, -9.0), (52, -4.6), (87, -2.9), (90, -.8), (90, 3.0), (66, 3.0), (60, 9.6), (36.0, 9.6), (34.2, 0.0), (32.0, -9.5), (28.0, -17.0), (22.5, -20.2), (16.0, -19.0), (10.5, -12.5), (7.4, -4.0), (7.4, 1.8), (3.6, 6.6), (-2.6, 7.0)]
""",
 """# profils des bras (mm, repere de la ferrure : la face de la plaque y est a 18,2 mm au-dessus de l'axe, son dessous a 16,3) : a 58 deg le coin de la peau vient a 31 mm de l'axe, sous lui ; le col passe donc dessous
JOUE = [(-7.2, 1.5), (-6.4, -4.5), (-2.0, -8.8), (6.0, -12.0), (18, -14.8), (30, -17.4), (Q_F[0] - 3, Q_F[1] - 8.4), (Q_F[0] + 5.5, Q_F[1] - 6.8), (62, -4.5), (103, 10.6), (104, 14.6), (24.2, 14.6), (23.6, 8.0), (22.4, .6), (19.4, -4.2), (14.0, -5.6), (9.6, -3.0), (7.4, 1.8), (3.6, 6.6), (-2.6, 7.0)]
GRIFFE = [(-7.2, 1.2), (-6.8, -3.2), (-2.6, -7.2), (6, -9.2), (13, -12.4), (20, -15.8), (27, -17.6), (33, -17.0), (37.4, -13.6), (40.2, -7.0), (43.6, 1.0), (50, 6.6), (64, 10.2), (67.5, 12.2), (67.5, 16.9), (37.0, 16.9), (36.0, 8.0), (35.2, -2.5), (33.6, -10.0), (31.4, -12.8), (28.0, -13.7), (23.5, -12.4), (18.5, -9.0), (13.5, -5.6), (9.4, -3.0), (7.4, 1.8), (3.6, 6.6), (-2.6, 7.0)]
"""),
("""    # languette claire dans l'encoche : dessus de la ferrure, biseautee dessous pour passer devant la levre
    g, d = xf - e["l"] / 2 + .015, xf + e["l"] / 2 - JEU; f = -(e["avant"] / MM - 1.5);""",
 """    # languette claire dans l'encoche : dessus de la ferrure, biseautee dessous ; 5,8 mm de jeu devant et 3,4 dehors, presque rien dedans : le trait noir en L de la photo DGA 1372
    g, d = xf - e["l"] / 2 + .015, xf + e["l"] / 2 - 3.4 * MM; f = -(e["avant"] / MM - 1.0);"""),
("""    p = feraille(MF, [(19.5, 7.6), (105, 7.6), (105, 10.8), (19.5, 10.8)], -17.2, 20.8, BLANC) + feraille(MF, [(23, -9.5), (30, -11), (34, 8), (24, 8)], -10.8, 10.8, BLANC)
    for a, b in ((-16.9, -10.5), (10.5, 20.5)):""",
 """    p = feraille(MF, [(22.5, 13.3), (105, 13.3), (105, 16.9), (22.5, 16.9)], -17.2, 19.6, BLANC) + feraille(MF, [(26, -7.0), (32, -8.6), (36, 13.8), (27, 13.8)], -10.8, 10.8, BLANC)
    for a, b in ((-16.9, -10.5), (10.5, 19.3)):"""),
("""    for a, b in ((-11.8, -7.3), (7.3, 11.8)): p = p + feraille(MA, adouci(GRIFFE, 1.6), a, b, BLANC, .02)
    oreille = lambda b: [(32.2, 9.6), (33.4, b + 1.4), (35.6, b), (39.5, b + 2.0), (56, 7.0), (56, 9.6)]      # semelle dont la pointe pend sous le bord avant de la plaque [M] N2PD
    for s in (1, -1): p = p + coulee([[(x * MM, y * MM, s * z * MM) for x, y in oreille(b)][::s] for z, b in ((11.4, 6.6), (17.5, 3.0), (24.0, 6.8))], BLANC).T(MA)
    p = p + feraille(MA, [(44, .5), (60, .5), (60, 7), (44, 7)], -7.6, 7.6, BLANC); R.append""",
 """    for a, b in ((-11.0, -7.0), (7.0, 11.0)): p = p + feraille(MA, adouci(GRIFFE, 1.6), a, b, BLANC, .02)
    oreille = lambda b: [(33.0, 16.9), (33.4, b + 1.4), (35.6, b), (39.5, b + 2.0), (58, 12.8), (58, 16.9)]      # patte dont la pointe pend sous le bord avant de la plaque [M] N2PD
    for s in (1, -1): p = p + coulee([[(x * MM, y * MM, s * z * MM) for x, y in oreille(b)][::s] for z, b in ((10.6, 6.6), (17.5, 3.0), (24.0, 6.8))], BLANC).T(MA)
    p = p + feraille(MA, [(42, 9.0), (62, 11.6), (62, 16.9), (42, 16.9)], -7.3, 7.3, BLANC); R.append"""),
("""p = q(MF, 6.4, -16.9, 20.5) + q(MA, 6.4, -11.8, 11.8) + q(MF, 6.4, -16.9, 20.5, Q_F[0], Q_F[1])""",
 """p = q(MF, 6.4, -16.9, 19.3) + q(MA, 6.4, -11.0, 11.0) + q(MF, 6.4, -16.9, 19.3, Q_F[0], Q_F[1])"""),
("""tige(3 * MM, 6.5 * MM, 2.4 * MM, 6, "cadmium_jaune", ch=.01)).T(MF @ tra(s * MM, 7.7 * MM, z * MM) @ rot("X", 90))""",
 """tige(3 * MM, 6.5 * MM, 2.4 * MM, 6, "cadmium_jaune", ch=.01)).T(MF @ tra(s * MM, 13.4 * MM, z * MM) @ rot("X", 90))
    for z in (-17.5, 17.5): p = p + hexa(7 * MM, 3.4 * MM, bout=2 * MM).T(MA @ tra(50 * MM, 9.2 * MM, z * MM) @ rot("X", 90))      # une vis par patte de la charniere simple"""),
# fond du logement : ouvertures sous les deux ferrures, bords paralleles a elles, jusqu'aux joues des deux bouts
("""    for xa, xb in ((148.72, 157.15), (160.10, 171.85), (171.95, 185.72), (187.08, 196.28)):
        S = []
        for x in (xa, (xa + xb) / 2, xb):
            a = AV(x) + .26 + (AR(x) - .32 - AV(x) - .26) * np.array(F); y = y_haut(np.full(10, x), a) - prof_fond(x); S.append(np.concatenate([np.stack([np.full(10, x), y + np.array(Hm), a], 1), np.stack([np.full(10, x), y + np.array(Hm) - .036, a + np.array([.036] + [0] * 9)], 1)[::-1], [(x, float(y_haut(x, AV(x))) - .37, a[0] + .036), (x, float(y_haut(x, AV(x))) - .37, a[0])]]))""",
 """    for xa, xb, ba, bb in ((148.54, 157.36, 0, 1), (160.36, 171.85, 1, 0), (171.95, 185.43, 0, 1), (187.04, 196.44, 1, 0)):      # ba, bb : 1 = bord d'une ouverture, oblique comme la ferrure et comme l'echancrure du panneau (module peau)
        S = []
        for x, k in ((xa, ba), ((xa + xb) / 2, (ba + bb) / 2), (xb, bb)):
            a = AV(x) + .26 + (AR(x) - .32 - AV(x) - .26) * np.array(F); X = x + .06 * k * (a[0] - a); y = y_haut(X, a) - prof_fond(x); S.append(np.concatenate([np.stack([X, y + np.array(Hm), a], 1), np.stack([X, y + np.array(Hm) - .036, a + np.array([.036] + [0] * 9)], 1)[::-1], [(x, float(y_haut(x, AV(x))) - .37, a[0] + .036), (x, float(y_haut(x, AV(x))) - .37, a[0])]]))"""),
# biellette en I : col plus mince devant la fourche du renvoi
("""B([(17, -8.6), (26, -9.6), (63, -9), (73, -4.6), (82, -4.4), (82, 4.4), (73, 4.6), (63, 9), (26, 9.6), (17, 8.6)], -9.4, 9.4, .03,""",
 """B([(17, -8.6), (26, -9.6), (62, -9), (71, -4.0), (82, -3.4), (82, 3.4), (71, 4.0), (62, 9), (26, 9.6), (17, 8.6)], -9.4, 9.4, .03,"""),
])
