"""Quatrieme serie : details releves sur les gros plans (coin avant, durites roses, miroir, boite brune, poulies, joint). A n'executer qu'une fois (copie d'avant : neuf_avant7)."""
import os, sys
sys.argv = ["x"]; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "corrige3.py"), encoding="utf-8").read().split("A, B = F(")[0])
A, B = F("neuf/nouveau_a.py"), F("neuf/nouveau_b.py")
A.r("S_COURROIES = (61.85, 60.62)", "S_COURROIES = (61.85, 59.95)")
A.r("(-3.9, 12.7, .76), (2.3, 13.3, .76)", "(-3.4, 12.0, .52), (-2.1, 12.0, .52)")
# platine du tube de prelevement : plus petite, peinte comme le caisson, bord rouge
A.r("c = enveloppe([(-1.42, -2.0, .38), (.95, -1.86, .40), (1.45, 1.35, .80), (.55, 1.75, .72), (-.55, .55, .85)], 24)", "c = enveloppe([(-1.42, -2.0, .38), (.95, -1.86, .40), (1.0, .95, .80), (.2, 1.30, .72), (-.55, .55, .85)], 24)")
A.r('bloc(c, .08, .19, .03, "inox").T(M) + aux(vis12(.17), [(-1.42, -2.0), (.95, -1.86), (1.55, 1.72)], .19).T(M)', 'bloc(c, .08, .19, .03, f).T(M) + aux(vis12(.17), [(-1.42, -2.0), (.95, -1.86), (-.35, 1.58)], .19).T(M)')
# coude en U : 0,5 in plus pres du moteur, fond remonte
A.r("C1 + D1 * 4.6, V(19.05, .75, 34.90), V(19.42, -.30, 34.98), V(19.12, -1.22, 35.45), V(18.35, -1.62, 36.45), V(17.75, -1.25, 38.10), V(17.32, -.45, 40.0)", "C1 + D1 * 4.5, V(18.80, .75, 34.72), V(18.98, -.20, 34.78), V(18.82, -1.05, 35.35), V(18.35, -1.42, 36.55), V(17.78, -1.08, 38.20), V(17.32, -.38, 40.0)")
# tube avant bas : il remonte derriere le coude et entre dans un manchon noir
A.r("V(19.6, -3.45, 37.35), V(18.95, -3.4, 36.3), V(17.9, -2.6, 35.55), V(17.2, -1.4, 35.2), V(16.55, -.2, 34.95), V(15.6, .45, 34.4), V(14.2, .1, 33.0), V(12.5, .5, 30.8), V(10.7, 1.7, 29.1), V(9.0, 2.2, 28.6)", "V(19.30, -3.86, 37.45), V(18.72, -3.62, 36.35), V(18.28, -2.95, 35.45), V(17.85, -2.0, 35.05), V(17.35, -.75, 35.10), V(16.70, .15, 34.92), V(15.55, .60, 34.20), V(14.16, .78, 33.45), V(12.5, 1.0, 31.8), V(10.7, 1.75, 29.6), V(9.0, 2.2, 28.6)")
A.r("    d = norme((1, -.30, -.28)); return p + revolution([(-.05, 1.0)", '''    P = S([V(15.0, .70, 33.88), V(14.16, .78, 33.45), V(12.9, .94, 32.2), V(11.9, 1.25, 31.1)], .4); p = p + balaye(P, .68, 18, "gaine_noire", lg=10.0) + tube(-.2, .2, .60, .72, 20, "inox", .01).T(repere(*au_long(P, .45)))
    d = norme((1, -.30, -.28)); return p + revolution([(-.05, 1.0)''')
# goupilles rouges vers le haut, tete du cote exterieur
A.r("collier_v(L(0, 0, 8.80), z, .86, .86, tete=_d(Q, -.42, .90, 0))", "collier_v(L(0, 0, 8.80), -z, .86, .86, tete=(1, .12, 0))")
A.r("collier_v(_bas(44.35), d, .54, .56, tete=(.35, .85, -.2))", "collier_v(_bas(44.35), d, .54, .56, tete=(1, .10, 0))"); A.r("collier_v(_bas(40.62), d, .54, .56, tete=(.1, .8, .6))", "collier_v(_bas(40.62), d, .54, .56, tete=(1, .15, 0))")
# tige doree : 0,9 in plus pres du moteur, manchon et ecrou 2 in plus en arriere
A.entre("    a, b = V(18.95, -3.80, 37.3), L(-.10, -3.32, -.45);", "+ tore(0, .53, .10, 22, 8, \"visserie\")", '''    a, b = V(17.85, -4.0, 36.9), L(-.10, -3.32, -.45); d = norme(b - a); p = p + balaye(droite(a + d * 3.2, b), .155, 12, "or_anodise") + (revolution([(-.6, 0), (-.6, .19), (-.55, .215), (1.85, .215), (1.92, .18), (1.92, .13), (2.6, .13)], 16, "inox", seuil=35) + six_pans(.46, .20, fin="visserie", z0=2.02, deux_faces=True) + six_pans(.50, .92, fin="nickel", z0=2.34, deux_faces=True)).T(repere(a, d)) ''')
# coin avant bas : dans le plan du cadre, qui recule de 0,24 in par pouce de profondeur
A.entre("    Y = repere(V(0, 0, 32.02), (0, 0, -1), (1, 0, 0)); c = adouci([(19.05, .82)", "    return p\n", '''    Y = repere(V(20.59, -3.0, 32.0), (.24, -.01, -.97), (.97, -.05, .24)); c = adouci([(-1.55, -2.0), (-4.45, -2.42), (-5.35, -.4), (-6.35, 1.35), (-6.45, 3.3), (-.95, 3.3), (-.95, 1.72), (-1.25, 1.28), (-1.83, .86), (-1.68, -.33)], [.38, .38, .3, .3, .1, .1, .25, .2, .25, .3])      # x vers la peau, y vers le bas, z vers l'arriere
    p = p + bloc(c, .02, .10, .02, f).T(Y) + bloc(adouci([(-1.95, -1.27), (-4.62, -1.72), (-5.10, -.10), (-5.28, 1.0), (-5.98, 1.65), (-6.05, 3.2), (-1.20, 3.2), (-1.24, 2.2), (-1.36, 1.85), (-1.78, 1.32), (-2.02, .62)], [.30, .30, .2, .25, .25, .1, .1, .1, .2, .2, .3]), .10, .26, .05, "mastic_creme", bas=.02).T(Y)
    p = p + bloc(adouci([(-2.24, 1.08), (-3.58, .92), (-3.58, 4.6), (-2.24, 4.6)], .30), .20, 1.75, .30, "mastic_creme", bas=.02).T(Y) + bloc(adouci([(-2.45, -.95), (-4.2, -1.2), (-4.5, .75), (-2.55, .80)], .25), .24, .40, .10, "mastic_creme", bas=.02).T(Y)
    for x, y in ((-2.52, -.90), (-1.83, 1.76), (-4.74, .25)):
        p = p + (revolution([(.20, .27), (.33, .27), (.35, .24), (.35, .1)], 18, "bronze") + bombee(.17, "cadmium_jaune").T(tra(0, 0, .34))).T(Y @ tra(x, y, 0))
    p = p + bloc(rect(.92, 1.86, .455, -.98, -.03), -.02, .34, .09, "gaine_noire", bas=.02).T(Y) + aux(revolution([(.32, .085), (.36, .075), (.37, 0)], 12, "peinture_blanche"), [(-1.05, -.14), (-1.0, .30)], 0).T(Y)
''')
A.ecrit()
# ================================================================== seconde moitie
B.t = B.t.replace('M = _axe(AXE_ALT, 0); f = "alu_coule"', 'M = _axe(AXE_ALT, 0); f = "alu_sable"').replace('M = _axe(AXE_CLIM, -1.6); f = "alu_coule"', 'M = _axe(AXE_CLIM, -1.6); f = "alu_sable"'); assert B.t.count('f = "alu_sable"') == 2; B.k += 1
B.entre('    p = p + revolution([(59.55, .6), (59.55, 1.32)', "    # bornes avant : deux goujons", '''    p = p + revolution([(59.12, .6), (59.12, 1.32), (59.16, 1.40), (59.44, 1.40), (59.48, 1.30), (59.54, 1.30), (59.58, 1.40), (59.68, 1.40), (59.72, 1.32)], 44, g, seuil=30).T(M) + revolution([(59.72, 1.32), (59.75, 1.16), (e + .22, 1.16), (e + .26, 1.32)], 44, "gaine_noire").T(M)
    p = p + revolution([(e + .26, 1.32), (e + .32, 1.40), (e + .72, 1.40), (e + .78, 1.34), (e + .78, .74), (e + .60, .70), (e + .60, .40)], 44, g, seuil=30).T(M) + (tige(-.1, .10, .42, 20, "acier_usine") + ecrou(.50, .26, tige_=.10)).T(M @ tra(0, 0, e + .56)) + aux(bombee(.10, "rouge_vif"), [polaire(.95, 35), polaire(.95, 52)], e + .78).T(M)
''')
# demarreur : poulie cannelee en avant, adaptateur plus plat
B.r("g = [(60.50, 1.2), (60.53, 1.72), (60.58, 1.86), (60.63, 1.86)]", "g = [(59.70, 1.2), (59.72, 1.72), (59.75, 1.86), (59.78, 1.86)]")
B.r("    for i in range(9):\n        g += [(60.665 + .085 * i, 1.76), (60.705 + .085 * i, 1.86)]", "    for i in range(15):\n        g += [(59.815 + .085 * i, 1.75), (59.855 + .085 * i, 1.86)]")
B.r("revolution(g + [(61.46, 1.86), (61.50, 1.5), (61.54, 1.5)], 52, \"acier_usine\", seuil=20)", "revolution(g + [(61.10, 1.86), (61.13, 1.5), (61.54, 1.5)], 52, \"acier_usine\", seuil=20)")
B.r("revolution([(57.75, 3.80), (57.80, 3.90), (59.75, 3.72), (59.95, 3.60), (60.05, 3.40)], 52, \"primaire_vert\", seuil=30)", "revolution([(57.75, 3.80), (57.80, 3.90), (59.10, 3.74), (59.30, 3.62), (59.38, 3.42)], 52, \"vert_fonderie\", seuil=30)")
B.r("58.75, 60.42, .12, \"boitier_beige\")", "58.10, 59.62, .12, \"boitier_beige\")"); B.r("[(8.05, 3.6), (8.05, 4.85), (6.6, 5.1)], 60.42)", "[(8.05, 3.6), (8.05, 4.85), (6.6, 5.1)], 59.62)")
# compresseur : bossages, raccords du dessus, cable de l'embrayage par-dessus
B.entre("    for y in (-.75, .75):                                                                                                    # raccords du dessus", "    p = p + revolution([(-.35, .74), (-.35, .90)", '''    for x, y, s0, s1 in ((8.78, 12.06, 57.65, 58.95), (9.10, 11.50, 57.55, 58.55)):                                          # bossages et vis du flasque arriere
        p = p + (tige(s0, s1, .235, 14, f, .04) + revolution([(s1, .16), (s1 + .02, .19), (s1 + .05, .19)], 14, "visserie") + six_pans(.30, .20, fin="visserie", z0=s1 + .05, deux_faces=True)).T(_axe((x, y), 0))
    p = p + bloc(rect(1.5, 1.3, .3, 0, 0), 0, .55, .12, f).T(repere(V(6.85, 11.95, 57.6), (0, 1, 0), (0, 0, -1))) + revolution([(.35, .62), (.55, .60), (1.35, .32), (1.42, .24), (1.42, 0)], 24, "alu_brut", seuil=40).T(repere(V(6.75, 12.0, 57.62), (-.06, 1, .10)))      # cone du raccord avant
    p = p + bloc(rect(1.1, 1.0, .25), 0, .60, .10, f).T(repere(V(7.0, 11.9, 58.75), (0, 1, 0), (0, 0, -1))) + (revolution([(0, .36), (.40, .36), (.42, .30)], 18, "alu_brut") + six_pans(.62, .26, fin="nickel", z0=.40, deux_faces=True) + revolution([(.66, .27), (.84, .25), (.86, 0)], 16, "nickel")).T(repere(V(7.0, 12.55, 58.75), (0, 0, -1)))
    p = p + bloc(rect(.52, .44, .10), 0, .34, .06, "nickel").T(repere(V(7.75, 12.35, 56.55), (0, 1, 0))) + tore(0, .20, .07, 16, 6, "nickel").T(repere(V(7.8, 13.05, 56.55), (1, 0, .2))) + balaye(souple([V(7.8, 13.02, 56.58), V(7.7, 13.0, 57.4), V(7.6, 12.86, 58.1), V(7.55, 12.62, 58.75), V(7.5, 12.15, 59.2), V(7.35, 11.75, 59.62)], .3), .085, 7, "gaine_noire")
''')
B.entre("    return p + balaye(souple([b + np.array([1.25, .90, -.45]), V(10.7, 12.6, 55.3)", "\n\n\ndef bras_tendeur", '''    return p + balaye(souple([b + np.array([1.25, .90, -.45]), V(10.1, 12.62, 53.55), V(9.0, 12.92, 54.0), V(8.3, 13.31, 55.2), V(7.85, 13.66, 56.35), V(7.7, 13.58, 56.82), V(7.66, 13.2, 56.92), V(7.64, 12.55, 56.88)], .35), .115, 9, "gaine_noire")''')
# durites roses : diametre 0,74, arche derriere le compresseur, puis elles plongent derriere le moteur
B.entre("    for pts in ([V(6.45, 12.85, 54.4)", "    # carburant : cloison vers rechauffeur", '''    for pts, dd in (([V(7.0, 12.50, 58.80), V(6.98, 13.20, 58.72), V(6.85, 13.62, 58.45), V(6.6, 13.81, 58.03), V(6.3, 13.82, 57.55), V(5.9, 13.70, 57.12), V(5.2, 13.42, 56.75), V(3.8, 12.95, 56.55), V(1.8, 12.5, 56.7), V(-.2, 12.2, 57.5), V(-1.7, 12.0, 59.2), V(-2.1, 11.95, 61.5), V(-2.1, 12.0, 70.9)], (.55, 2.05, 6.0, 12.5)),
                    ([V(6.72, 12.95, 57.55), V(6.62, 13.28, 57.15), V(6.5, 13.24, 56.45), V(6.3, 13.08, 55.6), V(5.7, 12.95, 54.95), V(4.4, 12.88, 54.62), V(2.4, 12.72, 54.55), V(.2, 12.52, 54.9), V(-1.7, 12.32, 56.0), V(-3.0, 12.12, 57.9), V(-3.4, 12.0, 60.6), V(-3.4, 12.0, 70.9)], (.95, 2.0, 6.5, 13.0))):
        q, P = dur(pts, .37, "manchon_rose", .55); r_ = r_ + q
        for i, d in enumerate(dd):
            a, t = au_long(P, d); r_ = r_ + tube(-.13, .13, .36, .405, 16, "inox" if i == 0 else "cable_blanc", .01).T(repere(a, t)); n_ = n_ + (ligature(*au_long(P, d + .35), .385, (.5, 1, 0)) if i in (1, 2) else Piece())
''')
# boite brune et miroir de lecture du niveau d'huile
B.entre("    M = repere(ps(-.6, 10.25, 60.4), (0, 1, .03), (0, 0, -1)); p = bloc(rect(3.6, 4.4, .12)", "\n\n\n# ================================================================== poutre centrale", '''    M = repere(ps(.9, 10.95, 60.75), (0, 1, .05), (0, 0, -1)); p = bloc(rect(3.3, 3.0, .10), 0, 2.2, .05, "ruban_brun").T(M) + aux(chc(.13), [(-1.4, -1.25), (1.4, -1.25), (-1.4, 1.25), (1.4, 1.25)], 2.2).T(M)
    E = repere((M @ np.array([-1.05, -1.5, 1.62, 1]))[:3], (1, 0, 0), M[:3, 2]); p = p + bloc(rect(.92, .42, .02), 0, .02, .003, "interieur_noir").T(E) + somme([boite((-.42, .42), (y - .012, y + .012), (.015, .026), "peinture_blanche").T(E) for y in (-.15, -.07, .10, .16)])
    p = p + somme([boite((x - .22, x + .22), (10.78, 10.95), (A_S - 70.95, A_S - 62.2), "primaire_vert", .04) for x in (.1, 1.8)]) + aux(connecteur(.42, 1.0, "acier_usine", "gaine_noire", 18, .7), [(-.05, -.75), (-.05, .75)], 0).T(repere(ps(.9, 12.0, 62.38), (0, 0, -1), (0, 1, 0)))
    M = repere(ps(4.0, 13.86, 61.45), (.80, -.28, .53), (0, 1, 0)); c = adouci([(-1.0, -.62), (1.0, -1.08), (1.0, 1.08), (-1.0, .62)], [.42, .16, .16, .42])
    p = p + bloc(c, 0, .10, .02, "primaire_vert").T(M) + bloc(adouci([(-.60, -.50), (.50, -.76), (.50, .76), (-.60, .50)], .10), .09, .125, .01, "acier_poli").T(M) + aux(rivet(.09), [(.78, -.80), (.78, .80), (-.78, -.40), (-.78, .40)], .10).T(M)
    a = (M @ np.array([.95, 0, .02, 1]))[:3]; return p + balaye(coude([a, a + np.array([-.35, .12, -.15]), np.array(ps(2.75, float(K.hauteur(61.9)) - 1.25, 61.9))], .15), .10, 8, "primaire_vert")''')
# poutre : faces inclinees vers le bas et l'interieur, grandes lumieres ovales
B.r("obl = [rect(2.2, .60, .30, x, -.10) for x in (5.6, 12.3, 18.8, 25.9, 32.2)]", "obl = [rect(2.75, .80, .40, x, .78) for x in (5.6, 12.1, 18.6, 25.1, 31.6)]")
B.r("extrusion([(0, -2.55), (L, -2.55), (L, 2.55), (0, 2.55)], .10, .18, trous, f)", "extrusion([(0, -2.24), (L, -2.24), (L, 2.24), (0, 2.24)], .10, .18, trous, f)")
B.r("p = p + extrusion([(0, -.72), (L, -.72), (L, .78), (0, .78)], 0, .08, obl, f).T(W)                                   # ame verticale", "p = p + extrusion([(0, .30), (L, .30), (L, .78), (0, .78)], 0, .08, fin=f).T(W)                                   # ame verticale courte sous la charniere\n        p = p + extrusion([(0, 0), (L, 0), (L, 1.56), (0, 1.56)], -.04, .04, obl, f).T(M @ np.array([[1, 0, 0, 0], [0, c * .783, c * .621, c * 1.35], [0, .621, -.783, -.62], [0, 0, 0, 1.0]]))      # face inclinee percee de lumieres ovales")
B.r("extrusion([(0, c * 2.10), (L, c * 2.10), (L, c * 2.58), (0, c * 2.58)], -.72, -.64, fin=f)", "extrusion([(0, c * .88), (L, c * .88), (L, c * 1.38), (0, c * 1.38)], -.70, -.62, fin=f)")
B.ecrit()
# ================================================================== boitier d'accessoires : fond 0,9 in plus en avant (la courroie de l'alternateur passe juste derriere)
M_ = F("src/pieces_moteur.py")
M_.r("(58.25, 7.15), (58.8, 6.35), (59.7, 5.7), (60.35, 5.4), (60.45, 5.2), (60.45, 0)], 72, f)", "(58.2, 7.15), (58.55, 6.35), (59.05, 5.7), (59.42, 5.4), (59.50, 5.2), (59.50, 0)], 72, f)")
M_.r("(58.6, 3.62), (60.2, 3.33), (60.43, 3.26), (60.48, 3.18), (60.48, 0)], 48, f, seuil=25)", "(58.4, 3.62), (59.35, 3.40), (59.55, 3.32), (59.60, 3.22), (59.60, 0)], 48, f, seuil=25)")
M_.r("[(57.7, 8.4), (58.1, 8.2), (60.2, 5.7), (60.2, 3.0), (57.7, 3.0)]", "[(57.7, 8.4), (58.1, 8.2), (59.3, 5.7), (59.3, 3.0), (57.7, 3.0)]")
M_.r("couronne(ecrou(.17, tige_=.1, n=8), 9, 60.45, 4.9, 30, \"ar\", th1=150)", "couronne(ecrou(.17, tige_=.1, n=8), 9, 59.50, 4.9, 30, \"ar\", th1=150)"); M_.r("[polaire(2.92, 60 * i + 10) for i in range(6)], 60.47)", "[polaire(2.92, 60 * i + 10) for i in range(6)], 59.58)")
M_.ecrit()
# ================================================================== joint rouge : plus pres de la peau, coins vifs, pas de languettes sur le montant arriere
C = F("src/pieces_capot.py")
C.r("A = [pt(32.10, l, c, .52) for l in np.linspace(abscisse(32.1, x=3.0), abscisse(32.1, y=yd(32) + .5), 22)]; B = [ny(s, yd(s) + .10, c, .52) for s in np.linspace(33.2, 68.2, 18)]; D = [pt(69.20, l, c, .52) for l in np.linspace(abscisse(69.2, y=yd(69.3) + .5), abscisse(69.2, x=3.0), 24)]", "A = [pt(32.04, l, c, .40) for l in np.linspace(abscisse(32.1, x=3.0), abscisse(32.1, y=yd(32) + .75), 22)] + [ny(32.04, yd(32) + .16, c, .40)]; B = [ny(s, yd(s) + .16, c, .40) for s in np.linspace(33.0, 68.4, 18)]; D = [ny(69.22, yd(69.3) + .16, c, .40)] + [pt(69.22, l, c, .40) for l in np.linspace(abscisse(69.2, y=yd(69.3) + .75), abscisse(69.2, x=3.0), 24)]")
C.r('T = coude(A + B + D, .8); r_ = r_ + balaye(T, .30, 10, "silicone_rouge", lg=10.0)', 'T = coude(A + B + D, .30); r_ = r_ + balaye(T, .285, 12, "silicone_rouge", lg=10.0)')
C.r("s = A_S - q[2]; u = np.array([-c, .06", "s = A_S - q[2]\n            if s > 67.5: continue                                                                           # aucune sur le montant arriere\n            u = np.array([-c, .06")
C.r('boite((-.085, .085), (.26, 1.46), (-.025, .025), "silicone_rouge")', 'boite((-.085, .085), (.22, 1.16 if s < 34 else 1.40), (-.025, .025), "silicone_rouge")')
C.ecrit()
N = F("src/finitions.py"); i = N.t.index('    "alu_coule": '); N.t = N.t[:i] + '    "alu_sable": ((.300, .302, .305), .52, .85, .10, .08, ((.60, .60, .60), .32), .40, "aluminium moulé sablé"),\n    "vert_fonderie": ((.120, .160, .125), .46, .1, .08, .08, ((.42, .43, .40), .35), .35, "fonderie peinte gris vert"),\n' + N.t[i:]; N.k += 1; N.ecrit()
J = F("jeux.py"); J.r("S(\"DEMARREUR poulies\", (*D_, 60.35), (*D_, 62.4), 2.7)", "S(\"DEMARREUR poulies\", (*D_, 61.6), (*D_, 62.45), 2.7); S(\"DEMARREUR cannelee\", (*D_, 59.8), (*D_, 61.0), 1.9)"); J.r("S(\"DEMARREUR adaptateur\", (*D_, 57.6), (*D_, 59.8), 3.9)", "S(\"DEMARREUR adaptateur\", (*D_, 57.6), (*D_, 59.2), 3.9)"); J.ecrit()
