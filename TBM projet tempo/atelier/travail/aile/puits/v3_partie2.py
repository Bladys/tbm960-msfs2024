# -*- coding: utf-8 -*-
"""corrections du 2e tour : bielle, equerre, attaches, ferrure, garniture"""
p = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/puits/essai_puits.py"; s = open(p, encoding="utf-8").read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
def bloc_(debut, fin, neuf):
    global s
    assert s.count(debut) == 1, debut; i = s.index(debut); j = s.index(fin, i); s = s[:i] + neuf + s[j:]

bloc_("def p_bielle():", "def repere_porte(", '''def p_bielle():
    """chape qui enjambe le bloc cadmie du fut, tube d'acier, carre et manchon clairs, bague noire, embout d'acier [M] photo Daher b pour le bout visible, [E] cote fut ; les faces perdues dans une autre piece ne sont pas dessinees. La rotule de l'embout est avec la porte"""
    q = Piece(); r = G.D_AXES["bielle"] / 2; c = enveloppe([(0, 0, .30), (.72, 0, .25)], 14); hexa = lambda R, z0, z1, i, f="acier_usine": revolution([(z0, i), (z0, R - .03), (z0 + .03, R), (z1 - .03, R), (z1, R - .03), (z1, i)], 6, f, seuil=20)
    for s in (-1, 1): q = q + gradins([(x, -y * s) for x, y in c], [(0, .335), (0, .42), (.03, .45)], "cadmium_jaune", dessous=True).T(MB @ (ZX if s > 0 else ZX @ rot("X", 180)))
    q = q + boite((-.45, .45), (-.25, .25), (.62, .90), "cadmium_jaune", .05).T(MB); L = LB
    t = revolution([(.89, .21), (1.02, .19), (1.02, .12)], 14, "cadmium_jaune") + hexa(.26, 1.03, 1.20, .12) + revolution([(1.19, .17), (L - 1.42, .17)], 12, "acier_usine") + boite((-.18, .18), (-.18, .18), (L - 1.44, L - 1.08), "alu_brosse", .035) + revolution([(L - 1.10, .165), (L - .76, .165)], 12, "alu_brosse")
    t = t + revolution([(L - .78, .15), (L - .78, .22), (L - .755, .235), (L - .645, .235), (L - .62, .22), (L - .62, .15)], 12, "noir_satin") + revolution([(L - .64, .19), (L - .30, .20)], 14, "acier_usine") + revolution([(0, .075), (.012, .075), (.012, 0)], 8, "noir_satin").T(repere((.18, 0, L - 1.26), UX, UY))
    E = MB @ tra(0, 0, L) @ repere((0, 0, 0), UX, UY); q = q + t.T(MB) + revolution([(-.115, .262), (-.115, .305), (-.085, .335), (.085, .335), (.115, .305), (.115, .262)], 20, "acier_usine").T(E)
    F = MB @ repere((0, 0, 0), UX, UY); q = q + (vis(.24, .02, .23, .15, "acier_usine").T(tra(0, 0, .45)) + vis(.24, .02, .23, .15, "cadmium_jaune", .13, .08).T(tra(0, 0, -.45) @ rot("X", 180))).T(F)
    for s in (-1, 1): q = q + revolution([(.275, r - .004), (.345, r - .004)], 10, "acier_usine").T(F @ repere((0, 0, 0), (0, 0, s)))
    return garde_sens(q)


''')
bloc_("def repere_porte(", "VIS_EQ = (", "")
# equerre : languette superposee autour de la vis du haut
rep('''c = (np.linalg.inv(M) @ np.r_[BP, 1])[:3]; YZ =''', '''q = q + gradins(adouci([(a - O[1], y - O[0]) for a, y in LANGUETTE], [.14, .16, .18, .18, .16, .2], 40), [(0, .10), (0, .13), (.015, .145)], LAQUE).T(M)
    c = (np.linalg.inv(M) @ np.r_[BP, 1])[:3]; YZ =''')
rep('def plan_porte(y, a, d):', 'LANGUETTE = [(-157.05, -31.22), (-156.34, -31.24), (-156.14, -31.98), (-156.44, -32.12), (-157.0, -32.14), (-157.14, -31.84)]      # [M] meme photo : seconde epaisseur autour de la vis du haut\ndef plan_porte(y, a, d):')
rep('''    for a, y in VIS_EQ: q = q + v.T(M @ tra(a + 156.6, y + 32.0, .10) @ rot("Z", 12))''', '''    for (a, y), h in zip(VIS_EQ, (.145, .10)): q = q + v.T(M @ tra(a + 156.6, y + 32.0, h) @ rot("Z", 12))''')
rep("((.03, .44, .20), (.13, .20, .14), (.36, -.50, .14), (.45, -.72, .20))", "((.03, .44, .23), (.13, .20, .18), (.36, -.50, .14), (.45, -.72, .20))")
rep('''    q = q + revolution([(-.27, r - .004), (.62, r - .004)], 10, "acier_usine").T(N)''', '''    q = q + revolution([(-.19, r)] + [(z, math.sqrt(.25 ** 2 - z * z)) for z in (-.19, -.10, 0, .10, .19)] + [(.19, r)], 16, "inox_poli", seuil=50).T(N)      # rotule de l'embout
    q = q + revolution([(-.27, r - .004), (.62, r - .004)], 10, "acier_usine").T(N)''')
# attaches
rep('''return gradins(C, [(0, 0), (0, .42), (.04, .45)], "noir_satin").T(M)''', '''return gradins(C, [(0, 0), (0, .42), (.04, .45)], "gris_boitier").T(M)''')
rep('''q = gradins(C, [(-.05, 0), (0, .06), (0, .42), (.03, .45), (.14, .45), (.17, .27)], "noir_satin").T(M)''', '''q = gradins(C, [(-.05, 0), (0, .06), (0, .42), (.03, .45), (.12, .45), (.16, .20)], "gris_boitier").T(M)''')
rep('''q = q + vis(.25, .04, .23, .17, "acier_phosphate", n=7).T(M @ tra(a + .39 * s, y, .27))''', '''q = q + vis(.25, .04, .23, .17, "acier_sombre", n=7).T(M @ tra(a + .39 * s, y, .20))''')
rep("C = [(-157.80, 3.12), (-157.74, 2.66), (-157.56, 2.02), (-157.27, 1.40), (-157.04, .98), (-157.00, .55), (-157.20, .20), (-157.60, .02), (-158.20, -.02), (-159.00, .08), (-159.10, .60), (-158.50, 1.6), (-158.40, 3.15)]",
    "C = [(-157.80, 3.12), (-157.74, 2.66), (-157.54, 2.02), (-157.20, 1.46), (-156.86, 1.02), (-156.68, .62), (-156.78, .10), (-157.15, -.16), (-157.70, -.20), (-158.60, -.14), (-159.04, .10), (-159.10, .60), (-158.50, 1.6), (-158.40, 3.15)]")
rep('''    for a, s, r in BOULONS: q = q + (revolution([(0, r), (.05, r - .01), (.05, .68 * r), (.42, .65 * r), (.48, .42 * r), (.48, 0)], 12 if r > .3 else 10, "noir_satin", seuil=30)).T(MF @ tra(a, s, .09))
    return garde_sens(q + vis(.27, .04, .25, .18, "noir_satin", .13, .06).T(repere((79.46, G.COMPAS_B0[1], G.COMPAS_B0[2]), UX, UY)))''',
'''    for a, s, r in BOULONS: h = .42 if r > .3 else .18; q = q + (revolution([(0, r), (.05, r - .01), (.05, .68 * r), (h, .65 * r), (h + .06, .42 * r), (h + .06, 0)], 12 if r > .3 else 10, "noir_satin", seuil=30)).T(MF @ tra(a, s, .09))      # celui du haut, court, laisse passer le flexible de frein
    return garde_sens(q)''')
# ferrure : oeillet derriere le collier du flexible ; tube de l'essieu hors de la fourche
rep("(79.41, -39.50, -158.03, .38), (79.41, -39.84, -158.30, .32), (79.60, -40.06, -158.62, .22)", "(79.50, -39.50, -158.18, .29), (79.50, -39.84, -158.34, .27), (79.66, -40.06, -158.60, .22)")
rep('''gradins(cercle(c[2], c[1], .42, 14), [(0, -.05), (0, .05)], g, dessous=True).T(tra(79.41, 0, 0) @ YA)''', '''gradins(cercle(c[2] - .35, c[1], .29, 14), [(0, -.05), (0, .05)], g, dessous=True).T(tra(79.50, 0, 0) @ YA) + vis(.20, .03, .18, .12, "cadmium_jaune").T(repere((79.55, c[1], c[2] - .35), UX, UY))''')
rep("revolution([(80.86, 1.42), (81.52, 1.42)], 18, g)", "revolution([(81.33, 1.42), (81.62, 1.42)], 18, g)")
open(p, "w", encoding="utf-8").write(s); print("ok partie 2")
